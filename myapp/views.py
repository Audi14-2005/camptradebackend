from django.shortcuts import render
from django.http import JsonResponse
from django.conf import settings
import json

# Initialize Supabase client
try:
    from supabase import create_client, Client
    supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
    SUPABASE_AVAILABLE = True
except ImportError:
    supabase = None
    SUPABASE_AVAILABLE = False

# Lazy imports to avoid memory issues on startup
RECOMMENDATION_AVAILABLE = None
FUTURE_PREDICTION_AVAILABLE = None
recommendation_service = None
future_prediction_service = None

def get_recommendation_service():
    """Lazy load recommendation service"""
    global recommendation_service, RECOMMENDATION_AVAILABLE
    if RECOMMENDATION_AVAILABLE is None:
        try:
            from .recommendation_service import recommendation_service
            RECOMMENDATION_AVAILABLE = True
        except ImportError:
            recommendation_service = None
            RECOMMENDATION_AVAILABLE = False
    return recommendation_service

def get_future_prediction_service():
    """Lazy load future prediction service"""
    global future_prediction_service, FUTURE_PREDICTION_AVAILABLE
    if FUTURE_PREDICTION_AVAILABLE is None:
        try:
            from .future_prediction_service import future_prediction_service
            FUTURE_PREDICTION_AVAILABLE = True
        except ImportError:
            future_prediction_service = None
            FUTURE_PREDICTION_AVAILABLE = False
    return future_prediction_service

def home(request):
    """Home page view"""
    context = {
        'supabase_available': SUPABASE_AVAILABLE,
        'recommendation_available': get_recommendation_service() is not None,
        'future_prediction_available': get_future_prediction_service() is not None,
        'supabase_url': settings.SUPABASE_URL
    }
    return render(request, 'myapp/home.html', context)

def test_supabase(request):
    """Test Supabase connection"""
    if not SUPABASE_AVAILABLE:
        return JsonResponse({
            'status': 'error',
            'message': 'Supabase package not installed. Run: python -m pip install --user supabase'
        })
    
    try:
        # Test connection by listing tables
        response = supabase.table('items').select('*').limit(1).execute()
        return JsonResponse({
            'status': 'success',
            'message': 'Supabase connection successful',
            'tables': ['items', 'ratings', 'searches'],
            'test_data': response.data if response.data else 'No data found',
            'response_info': {
                'count': len(response.data) if response.data else 0,
                'status_code': getattr(response, 'status_code', 'unknown')
            }
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Supabase connection failed: {str(e)}',
            'error_type': type(e).__name__
        })

def supabase_data(request):
    """Get data from Supabase tables"""
    if not SUPABASE_AVAILABLE:
        return JsonResponse({
            'status': 'error',
            'message': 'Supabase package not installed'
        })
    
    try:
        # Get data from all tables
        items = supabase.table('items').select('*').limit(10).execute()
        ratings = supabase.table('ratings').select('*').limit(10).execute()
        searches = supabase.table('searches').select('*').limit(10).execute()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Data retrieved successfully',
            'data': {
                'items': items.data,
                'ratings': ratings.data,
                'searches': searches.data
            },
            'counts': {
                'items': len(items.data) if items.data else 0,
                'ratings': len(ratings.data) if ratings.data else 0,
                'searches': len(searches.data) if searches.data else 0
            }
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error retrieving data: {str(e)}',
            'error_type': type(e).__name__
        })

def get_items(request):
    """Get items from Supabase"""
    if not SUPABASE_AVAILABLE:
        return JsonResponse({'status': 'error', 'message': 'Supabase not available'})
    
    try:
        response = supabase.table('items').select('*').execute()
        return JsonResponse({
            'status': 'success',
            'data': response.data,
            'count': len(response.data) if response.data else 0,
            'message': f'Found {len(response.data) if response.data else 0} items'
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error: {str(e)}',
            'error_type': type(e).__name__
        })

def get_ratings(request):
    """Get ratings from Supabase"""
    if not SUPABASE_AVAILABLE:
        return JsonResponse({'status': 'error', 'message': 'Supabase not available'})
    
    try:
        response = supabase.table('ratings').select('*').execute()
        return JsonResponse({
            'status': 'success',
            'data': response.data,
            'count': len(response.data) if response.data else 0,
            'message': f'Found {len(response.data) if response.data else 0} ratings'
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error: {str(e)}',
            'error_type': type(e).__name__
        })

def get_searches(request):
    """Get searches from Supabase"""
    if not SUPABASE_AVAILABLE:
        return JsonResponse({'status': 'error', 'message': 'Supabase not available'})
    
    try:
        response = supabase.table('searches').select('*').execute()
        return JsonResponse({
            'status': 'success',
            'data': response.data,
            'count': len(response.data) if response.data else 0,
            'message': f'Found {len(response.data) if response.data else 0} searches'
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error: {str(e)}',
            'error_type': type(e).__name__
        })

def get_recommendations(request):
    """Get recommendations for a user"""
    recommendation_service = get_recommendation_service()
    if not recommendation_service:
        return JsonResponse({
            'status': 'error',
            'message': 'Recommendation service not available'
        })
    
    try:
        user_id = request.GET.get('user_id')
        query = request.GET.get('query', None)
        topk = int(request.GET.get('topk', 10))
        alpha = float(request.GET.get('alpha', 0.6))
        
        if not user_id:
            return JsonResponse({
                'status': 'error',
                'message': 'user_id parameter is required'
            })
        
        recommendations = recommendation_service.recommend(
            user_id=user_id,
            query=query,
            topk=topk,
            alpha=alpha
        )
        
        return JsonResponse({
            'status': 'success',
            'user_id': user_id,
            'query': query,
            'recommendations': recommendations,
            'count': len(recommendations)
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error generating recommendations: {str(e)}',
            'error_type': type(e).__name__
        })

def initialize_models(request):
    """Initialize recommendation models"""
    recommendation_service = get_recommendation_service()
    if not recommendation_service:
        return JsonResponse({
            'status': 'error',
            'message': 'Recommendation service not available'
        })
    
    try:
        success = recommendation_service.initialize_models()
        if success:
            return JsonResponse({
                'status': 'success',
                'message': 'Models initialized successfully'
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': 'Failed to initialize models'
            })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error initializing models: {str(e)}',
            'error_type': type(e).__name__
        })

def get_model_status(request):
    """Get recommendation model status"""
    recommendation_service = get_recommendation_service()
    if not recommendation_service:
        return JsonResponse({
            'status': 'error',
            'message': 'Recommendation service not available'
        })
    
    try:
        return JsonResponse({
            'status': 'success',
            'model_loaded': recommendation_service.model_loaded,
            'supabase_available': SUPABASE_AVAILABLE,
            'recommendation_available': True
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error getting model status: {str(e)}',
            'error_type': type(e).__name__
        })

def user_recommendations(request, user_id):
    """Get all items with recommendations for a specific user"""
    if not SUPABASE_AVAILABLE:
        return JsonResponse({
            'status': 'error',
            'message': 'Supabase not available'
        })
    
    try:
        # Get all items from Supabase
        items_response = supabase.table('items').select('*').execute()
        all_items = items_response.data if items_response.data else []
        
        # Get recommendations for the user
        recommended_items = []
        recommendation_service = get_recommendation_service()
        if recommendation_service:
            try:
                # Initialize models if not already done
                if not recommendation_service.model_loaded:
                    recommendation_service.initialize_models()
                
                # Get top 10 recommendations
                recommendations = recommendation_service.recommend(
                    user_id=user_id,
                    topk=10,
                    alpha=1.0  # Pure collaborative filtering
                )
                
                # Extract item IDs from recommendations
                recommended_item_ids = [rec['item_id'] for rec in recommendations]
                
                # Mark recommended items
                for item in all_items:
                    if item['item_id'] in recommended_item_ids:
                        item['recommended'] = True
                        recommended_items.append(item)
                    else:
                        item['recommended'] = False
                
                # Remove recommended items from the main list to avoid duplication
                non_recommended_items = [item for item in all_items if not item['recommended']]
                
            except Exception as e:
                print(f"Error getting recommendations: {e}")
                # If recommendation fails, mark all items as not recommended
                for item in all_items:
                    item['recommended'] = False
                recommended_items = []
                non_recommended_items = all_items
        else:
            # If recommendation service not available, mark all items as not recommended
            for item in all_items:
                item['recommended'] = False
            recommended_items = []
            non_recommended_items = all_items
        
        # Combine recommended items first, then non-recommended items
        final_items = recommended_items + non_recommended_items
        
        return JsonResponse({
            'status': 'success',
            'user_id': user_id,
            'total_items': len(final_items),
            'recommended_count': len(recommended_items),
            'items': final_items
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error getting user recommendations: {str(e)}',
            'error_type': type(e).__name__
        })

def item_price_prediction(request, item_id, timestamp):
    """Get price prediction for an item at a specific timestamp"""
    future_prediction_service = get_future_prediction_service()
    if not future_prediction_service:
        return JsonResponse({
            'status': 'error',
            'message': 'Future prediction service not available'
        })
    
    try:
        # Initialize service if not already done
        if not future_prediction_service.model_loaded:
            if not future_prediction_service.initialize_service():
                return JsonResponse({
                    'status': 'error',
                    'message': 'Failed to initialize prediction service'
                })
        
        # Get prediction
        result = future_prediction_service.predict_for_item_on_date(item_id, timestamp)
        
        if "error" in result and result["error"]:
            return JsonResponse({
                'status': 'error',
                'message': result['error'],
                'item_id': item_id,
                'timestamp': timestamp
            })
        
        return JsonResponse({
            'status': 'success',
            'item_id': item_id,
            'timestamp': timestamp,
            'last_price': result['last_price'],
            'predicted_price': result['predicted_price'],
            'recommendation': result['recommendation'],
            'price_change': result['price_change'],
            'price_change_percent': result['price_change_percent']
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'Error getting price prediction: {str(e)}',
            'error_type': type(e).__name__
        })
