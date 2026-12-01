from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.auth import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from ..models import Comment, Post
from .serializers import CommentSerializer
import json

@csrf_exempt
@require_http_methods(["GET"])
def comment_list(request, post_id=None):
    """
    Retrieve all comments for a specific post or all comments if no post_id is provided.
    """
    try:
        if post_id:
            comments = Comment.objects.filter(post_id=post_id).select_related('user', 'post')
        else:
            comments = Comment.objects.all().select_related('user', 'post')

        serializer = CommentSerializer(comments, many=True)
        return JsonResponse(serializer.data, safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
@login_required
def comment_create(request, post_id):
    """
    Create a new comment for a specific post.
    """
    try:
        data = json.loads(request.body)
        user = request.user
        post = Post.objects.get(id=post_id)

        comment_data = {
            'content': data.get('content', ''),
            'user': user.id,
            'post': post.id
        }

        serializer = CommentSerializer(data=comment_data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data, status=201)
        return JsonResponse(serializer.errors, status=400)
    except Post.DoesNotExist:
        return JsonResponse({'error': 'Post not found'}, status=404)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["PUT", "PATCH"])
@login_required
def comment_update(request, comment_id):
    """
    Update an existing comment.
    """
    try:
        comment = Comment.objects.get(id=comment_id)
        if comment.user != request.user:
            return JsonResponse({'error': 'You do not have permission to edit this comment'}, status=403)

        data = json.loads(request.body)
        serializer = CommentSerializer(comment, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=400)
    except Comment.DoesNotExist:
        return JsonResponse({'error': 'Comment not found'}, status=404)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
@login_required
def comment_delete(request, comment_id):
    """
    Delete an existing comment.
    """
    try:
        comment = Comment.objects.get(id=comment_id)
        if comment.user != request.user:
            return JsonResponse({'error': 'You do not have permission to delete this comment'}, status=403)

        comment.delete()
        return JsonResponse({'message': 'Comment deleted successfully'}, status=204)
    except Comment.DoesNotExist:
        return JsonResponse({'error': 'Comment not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def comment_list_api(request):
    """
    API endpoint to list all comments.
    """
    try:
        comments = Comment.objects.all().select_related('user', 'post')
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@transaction.atomic
def comment_create_api(request):
    """
    API endpoint to create a new comment.
    """
    try:
        serializer = CommentSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def comment_update_api(request, comment_id):
    """
    API endpoint to update an existing comment.
    """
    try:
        comment = Comment.objects.get(id=comment_id)
        if comment.user != request.user:
            return Response({'error': 'You do not have permission to edit this comment'}, status=status.HTTP_403_FORBIDDEN)

        serializer = CommentSerializer(comment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Comment.DoesNotExist:
        return Response({'error': 'Comment not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def comment_delete_api(request, comment_id):
    """
    API endpoint to delete an existing comment.
    """
    try:
        comment = Comment.objects.get(id=comment_id)
        if comment.user != request.user:
            return Response({'error': 'You do not have permission to delete this comment'}, status=status.HTTP_403_FORBIDDEN)

        comment.delete()
        return Response({'message': 'Comment deleted successfully'}, status=status.HTTP_204_NO_CONTENT)
    except Comment.DoesNotExist:
        return Response({'error': 'Comment not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)