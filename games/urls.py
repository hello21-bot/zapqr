from django.urls import path
from . import views

urlpatterns = [
    # These are the URLs for the games themselves
    path('flappy-bird/', views.flappy_bird_view, name='game_flappy_bird'),
    path('tetris/', views.tetris_view, name='game_tetris'),
    path('doodle-jump/', views.doodle_jump_view, name='game_doodle_jump'),
    path('connect-4/', views.connect_4_view, name='game_connect_4'),
    path('api/submit-score/', views.submit_score_view, name='submit_score'),
]   