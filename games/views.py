from django.shortcuts import render, redirect
from django.http import JsonResponse
from login.models import User
from .models import GameResult
import json
from datetime import datetime, timedelta
from django.db import transaction

# --- Game Rules for Anti-Cheat ---
GAME_RULES = {
    'flappy_bird': {
        'max_reasonable_score': 700,
        'points_per_score': 1
    },
    'tetris': {
        'max_reasonable_score': 100000,
        'points_per_score': 0.01
    },
    'doodle_jump': {
        'max_reasonable_score': 50000,
        'points_per_score': 0.01   # 1 point per 100 score
    },
    'connect_4': {
        'max_reasonable_score': 1,
        'points_per_score': 50
    }
}


# --- Game Rendering Views ---
def flappy_bird_view(request):
    if not request.session.get('user_email') and not request.session.get('user_id'):
        return redirect('login')
    return render(request, 'games/flappy_bird.html')


def tetris_view(request):
    if not request.session.get('user_email') and not request.session.get('user_id'):
        return redirect('login')
    return render(request, 'games/tetris.html')


def doodle_jump_view(request):
    if not request.session.get('user_email') and not request.session.get('user_id'):
        return redirect('login')
    return render(request, 'games/doodle_jump.html')


def connect_4_view(request):
    if not request.session.get('user_email') and not request.session.get('user_id'):
        return redirect('login')
    return render(request, 'games/connect_4.html')


# --- Score Submission View ---
def submit_score_view(request):

    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)

    # Authentication
    user_email = request.session.get('user_email')
    user_id = request.session.get('user_id')

    if not user_email and not user_id:
        return JsonResponse({'status': 'error', 'message': 'Not logged in'}, status=401)

    try:
        # Fetch user
        if user_id:
            user = User.objects.get(pk=user_id)
        else:
            user = User.objects.get(email=user_email)

        # Parse payload
        try:
            raw = request.body
            if raw:
                payload = json.loads(raw.decode('utf-8')) if isinstance(raw, (bytes, bytearray)) else json.loads(raw)
            else:
                payload = {}
        except:
            payload = request.POST.dict()

        # Extract fields
        score = payload.get('score') or payload.get('points')
        game_id = payload.get('game_id') or payload.get('game')
        metadata = payload.get('metadata', {}) or {}

        if score is None or game_id is None:
            return JsonResponse({'status': 'error', 'message': 'Missing score or game_id'}, status=400)

        # Parse metadata if string
        if isinstance(metadata, str):
            try:
                metadata = json.loads(metadata)
            except:
                metadata = {'raw_metadata': metadata}

        # Parse score
        try:
            score_num = float(score)
        except:
            return JsonResponse({'status': 'error', 'message': 'Score must be numeric'}, status=400)

        # Validate game id
        if game_id not in GAME_RULES:
            return JsonResponse({'status': 'error', 'message': 'Invalid game ID'}, status=400)

        # --- DEDUPLICATE using request_id ---
        request_id = None
        if isinstance(metadata, dict):
            request_id = metadata.get('request_id')

        if request_id:
            existing = GameResult.objects.filter(
                user=user,
                game_name=game_id,
                metadata__request_id=request_id
            )
            if existing.exists():
                user.refresh_from_db(fields=['lifetime_points'])
                return JsonResponse({
                    'status': 'success',
                    'message': 'Duplicate submission ignored.',
                    'earned_points': 0,
                    'new_total_points': int(user.lifetime_points or 0)
                })

        # Spam throttle
        last_submit_time_str = request.session.get('last_submit_time')
        if last_submit_time_str:
            try:
                last_submit_time = datetime.fromisoformat(last_submit_time_str)
                if (datetime.now() - last_submit_time) < timedelta(seconds=3):
                    return JsonResponse({'status': 'error', 'message': 'Submitting scores too quickly'}, status=429)
            except:
                pass

        # Score reasonableness
        rules = GAME_RULES[game_id]
        if score_num < 0 or score_num > rules['max_reasonable_score']:
            GameResult.objects.create(
                user=user,
                game_name=game_id,
                points_earned=0,
                metadata={'reported_score': score_num, 'reason': 'suspicious_score', **metadata}
            )
            request.session['last_submit_time'] = datetime.now().isoformat()
            return JsonResponse({
                'status': 'success',
                'message': 'Score recorded (suspicious).',
                'earned_points': 0,
                'new_total_points': int(user.lifetime_points or 0)
            })

        # Calculate awarded points
        points_to_add = int(score_num * rules['points_per_score'])

        # Atomic DB update: create the GameResult.
        # NOTE: do NOT update User.lifetime_points here because a post_save signal
        # on GameResult already increments the user's lifetime_points. Updating
        # both places would double the points.
        with transaction.atomic():
            GameResult.objects.create(
                user=user,
                game_name=game_id,
                points_earned=points_to_add,
                metadata={'reported_score': score_num, **metadata}
            )
            # <-- removed duplicate User.objects.update(...) call here -->

        # Refresh
        user.refresh_from_db(fields=['lifetime_points'])
        request.session['last_submit_time'] = datetime.now().isoformat()

        return JsonResponse({
            'status': 'success',
            'message': 'Score submitted!',
            'earned_points': points_to_add,
            'new_total_points': int(user.lifetime_points or 0)
        })

    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
