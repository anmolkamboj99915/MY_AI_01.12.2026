import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

const PostDetailPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [post, setPost] = useState(null);
  const [comments, setComments] = useState([]);
  const [newComment, setNewComment] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { currentUser } = useAuth();

  useEffect(() => {
    const fetchPostAndComments = async () => {
      try {
        setLoading(true);
        const [postResponse, commentsResponse] = await Promise.all([
          axios.get(`/api/posts/${id}/`),
          axios.get(`/api/posts/${id}/comments/`)
        ]);
        setPost(postResponse.data);
        setComments(commentsResponse.data);
      } catch (err) {
        setError(err.response?.data?.detail || 'Failed to fetch post and comments');
      } finally {
        setLoading(false);
      }
    };

    fetchPostAndComments();
  }, [id]);

  const handleAddComment = async () => {
    if (!newComment.trim()) return;

    try {
      const response = await axios.post(
        `/api/posts/${id}/comments/`,
        { content: newComment },
        { headers: { Authorization: `Token ${currentUser?.token}` } }
      );
      setComments([...comments, response.data]);
      setNewComment('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add comment');
    }
  };

  const handleDeleteComment = async (commentId) => {
    try {
      await axios.delete(`/api/posts/${id}/comments/${commentId}/`, {
        headers: { Authorization: `Token ${currentUser?.token}` }
      });
      setComments(comments.filter(comment => comment.id !== commentId));
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete comment');
    }
  };

  if (loading) return <div className="text-center py-8">Loading...</div>;
  if (error) return <div className="text-center py-8 text-red-500">{error}</div>;
  if (!post) return <div className="text-center py-8">Post not found</div>;

  return (
    <div className="max-w-3xl mx-auto p-4">
      <div className="bg-white shadow-md rounded-lg p-6 mb-6">
        <h1 className="text-3xl font-bold mb-4">{post.title}</h1>
        <p className="text-gray-600 mb-4">By {post.author?.username || 'Unknown'} on {new Date(post.created_at).toLocaleDateString()}</p>
        <div className="prose max-w-none" dangerouslySetInnerHTML={{ __html: post.content }} />
      </div>

      <div className="bg-white shadow-md rounded-lg p-6">
        <h2 className="text-xl font-semibold mb-4">Comments ({comments.length})</h2>

        {currentUser && (
          <div className="mb-6">
            <textarea
              value={newComment}
              onChange={(e) => setNewComment(e.target.value)}
              className="w-full p-2 border rounded-md mb-2"
              placeholder="Add a comment..."
              rows="3"
            />
            <button
              onClick={handleAddComment}
              className="bg-blue-500 text-white px-4 py-2 rounded-md hover:bg-blue-600"
            >
              Post Comment
            </button>
          </div>
        )}

        <div className="space-y-4">
          {comments.length === 0 ? (
            <p className="text-gray-500">No comments yet. Be the first to comment!</p>
          ) : (
            comments.map(comment => (
              <div key={comment.id} className="border-b pb-4 last:border-b-0 last:pb-0">
                <div className="flex justify-between items-start">
                  <div>
                    <p className="font-medium">{comment.author?.username || 'Anonymous'}</p>
                    <p className="text-sm text-gray-500">{new Date(comment.created_at).toLocaleString()}</p>
                    <p className="mt-1">{comment.content}</p>
                  </div>
                  {currentUser?.id === comment.author?.id && (
                    <button
                      onClick={() => handleDeleteComment(comment.id)}
                      className="text-red-500 hover:text-red-700"
                    >
                      Delete
                    </button>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default PostDetailPage;