from django.shortcuts import render, redirect
from django.utils import timezone
from .models import User
from datetime import timedelta
from django.http import JsonResponse
import json
from django.urls import reverse

# Import game results so we can show recent results + lifetime points
from games.models import GameResult


# ------------------------------------------------------------
# SIGNUP
# ------------------------------------------------------------
def signup(request):
    if request.method == "POST":
        name = request.POST.get('name')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        email = request.POST.get('email')
        phone = request.POST.get('phone')

        if not email:
            return render(request, "login/signup.html", {"error": "Email is required!"})

        if User.objects.filter(email=email).exists():
            return render(request, "login/signup.html", {"error": "Email already registered, please login"})

        user = User.objects.create(
            name=name,
            age=age if age else None,
            gender=gender,
            email=email,
            phone=phone if phone else None
        )

        request.session['user_email'] = user.email
        request.session['login_time'] = timezone.now().isoformat()
        
        return redirect('home')

    return render(request, "login/signup.html")



# ------------------------------------------------------------
# LOGIN PAGE RENDER
# ------------------------------------------------------------
def login_view(request):
    return render(request, "login/login.html")



# ------------------------------------------------------------
# LOGIN VALIDATION (AJAX from fetch)
# ------------------------------------------------------------
def validate_email_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email_to_check = data.get('email')

            if not email_to_check:
                return JsonResponse({'error': 'Email not provided'}, status=400)

            user = User.objects.get(email=email_to_check)

            # Reset session
            request.session.flush()
            request.session['user_email'] = user.email
            request.session['login_time'] = timezone.now().isoformat()

            return JsonResponse({
                'exists': True,
                'next_step_url': reverse('home')
            })

        except User.DoesNotExist:
            return JsonResponse({
                'exists': False,
                'message': 'Email not found. Please sign up.'
            })

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=405)



# ------------------------------------------------------------
# HOME PAGE — SHOW LIFETIME POINTS + RECENT GAMES
# ------------------------------------------------------------
def home(request):
    email = request.session.get('user_email')
    if not email:
        return redirect('login')

    try:
        user = User.objects.get(email=email)

        # Lifetime Points
        lifetime_points = int(user.lifetime_points or 0)

        # Latest 10 recent games
        recent_games = GameResult.objects.filter(user=user).order_by('-created_at')[:10]

        return render(request, "login/home.html", {
            "user": user,
            "lifetime_points": lifetime_points,
            "recent_games": recent_games,
        })

    except User.DoesNotExist:
        request.session.flush()
        return redirect('login')



# ------------------------------------------------------------
# LOGOUT — RECORD TIME SPENT
# ------------------------------------------------------------
def logout_view(request):
    email = request.session.get('user_email')
    login_time = request.session.get('login_time')

    if email and login_time:
        try:
            user = User.objects.get(email=email)
            login_time = timezone.datetime.fromisoformat(login_time)
            logout_time = timezone.now()
            session_duration = logout_time - login_time

            if user.total_time_spent:
                user.total_time_spent += session_duration
            else:
                user.total_time_spent = session_duration

            user.save()
        except User.DoesNotExist:
            pass

    request.session.flush()
    return redirect('login')



# ------------------------------------------------------------
# STATIC PAGES
# ------------------------------------------------------------
def about_view(request):
    return render(request, 'login/about.html')

def follow_view(request):
    return render(request, 'login/follow.html')

def founders_view(request):
    return render(request, 'login/founders.html')

def contact_view(request):
    return render(request, 'login/contact.html')

def game_1_view(request):
    return render(request, 'login/game_1.html')

def game_2_view(request):
    return render(request, 'login/game_2.html')

def game_3_view(request):
    return render(request, 'login/game_3.html')

def game_4_view(request):
    return render(request, 'login/game_4.html')
