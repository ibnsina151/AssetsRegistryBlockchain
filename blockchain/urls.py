from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'assets', views.AssetViewSet)
router.register(r'transactions', views.TransactionViewSet)
router.register(r'blocks', views.BlockViewSet)
router.register(r'authorities', views.AuthorityViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('assets/', views.asset_list, name='asset_list'),
    path('assets/create/', views.create_asset, name='create_asset'),
    path('assets/<int:asset_id>/transfer/', views.transfer_asset, name='transfer_asset'),
    path('blocks/', views.block_list, name='block_list'),
    path('blocks/propose/', views.propose_block_template, name='propose_block'),
    path('blocks/<int:block_id>/sign/', views.sign_block, name='sign_block'),
    path('transactions/create/', views.create_transaction_template, name='create_transaction'),
]