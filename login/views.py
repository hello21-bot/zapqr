from django.shortcuts import render, redirect
from django.utils import timezone
from .models import User, UserSession
from datetime import timedelta
from django.http import JsonResponse
import json
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.db.models import F

from games.models import GameResult


def signup(request):
    if request.method == "POST":
        name = request.POST.get('name')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        location = request.POST.get('location')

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

        UserSession.objects.create(
            user=user,
            name=user.name,
            email=user.email,
            age=user.age,
            gender=user.gender,
            location=location or "unknown",
            last_heartbeat=timezone.now()
        )

        return redirect('home')

    return render(request, "login/signup.html")


def login_view(request):
    return render(request, "login/login.html")


def validate_email_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email_to_check = data.get('email')
            location = data.get('location')

            if not email_to_check:
                return JsonResponse({'error': 'Email not provided'}, status=400)

            user = User.objects.get(email=email_to_check)

            request.session.flush()
            request.session['user_email'] = user.email
            request.session['login_time'] = timezone.now().isoformat()

            UserSession.objects.create(
                user=user,
                name=user.name,
                email=user.email,
                age=user.age,
                gender=user.gender,
                location=location or "unknown",
                last_heartbeat=timezone.now()
            )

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


def home(request):
    email = request.session.get('user_email')
    if not email:
        return redirect('login')

    try:
        user = User.objects.get(email=email)

        lifetime_points = int(user.lifetime_points or 0)

        recent_games = GameResult.objects.filter(user=user).order_by('-created_at')[:10]

        return render(request, "login/home.html", {
            "user": user,
            "lifetime_points": lifetime_points,
            "recent_games": recent_games,
        })

    except User.DoesNotExist:
        request.session.flush()
        return redirect('login')


@require_http_methods(["POST"])
def heartbeat(request):
    email = request.session.get('user_email')

    if not email:
        return JsonResponse({'error': 'Not authenticated'}, status=401)

    try:
        data = json.loads(request.body)
        seconds_elapsed = data.get('seconds', 0)

        if seconds_elapsed > 0:
            duration = timedelta(seconds=seconds_elapsed)

            User.objects.filter(email=email).update(
                total_time_spent=F('total_time_spent') + duration
            )

            UserSession.objects.filter(
                email=email,
                is_active=True
            ).update(
                session_duration=F('session_duration') + duration,
                last_heartbeat=timezone.now()
            )

        return JsonResponse({'status': 'ok'})

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def logout_view(request):
    email = request.session.get('user_email')
    login_time = request.session.get('login_time')

    if email and login_time:
        try:
            login_time = timezone.datetime.fromisoformat(login_time)
            logout_time = timezone.now()
            duration = logout_time - login_time

            UserSession.objects.filter(
                email=email,
                is_active=True
            ).update(
                session_end=logout_time,
                session_duration=F('session_duration') + duration,
                is_active=False,
                ended_cleanly=True
            )

        except Exception:
            pass

    request.session.flush()
    return redirect('login')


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
