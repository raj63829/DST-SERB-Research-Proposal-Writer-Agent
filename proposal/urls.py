from django.urls import path

from . import views

app_name = 'proposal'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('research/', views.research_list, name='research_list'),
    path('research/new/', views.research_create, name='research_create'),
    path('research/seed/', views.seed_sample_ideas, name='seed_sample_ideas'),
    path('research/<int:research_id>/', views.research_detail, name='research_detail'),
    path('research/<int:research_id>/literature/', views.literature_search_view, name='literature_search'),
    path('research/<int:research_id>/gap/', views.find_gap_view, name='find_gap'),
    path('research/<int:research_id>/generate/', views.generate_proposal_view, name='generate_proposal'),
    path('research/<int:research_id>/proposal/', views.proposal_detail, name='proposal_detail'),
    path('research/<int:research_id>/proposal/pdf/', views.proposal_pdf, name='proposal_pdf'),
    path('research/<int:research_id>/proposal/recheck/', views.recheck_quality, name='recheck_quality'),
]


