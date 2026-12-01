import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { format } from 'date-fns';

const PostList = () => {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const navigate = useNavigate();

  const fetchPosts = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await axios.get('/api/posts/', {
        params: {
          page,
          page_size: 10
        },
        headers: {
          'Content-Type': 'application/json'
        }
      });

      if (response.data.results && response.data.results.length > 0) {
        setPosts(prevPosts => [...prevPosts, ...response.data.results]);
        setHasMore(response.data.next !== null);
      } else {
        setHasMore(false);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch posts');
      console.error('Error fetching posts:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPosts();
  }, [page]);

  const handleLoadMore = () => {
    setPage(prevPage => prevPage + 1);
  };

  const handlePostClick = (postId) => {
    navigate(`/posts/${postId}`);
  };

  if (error) {
    return (
      <Alert variant="destructive">
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      {posts.length === 0 && !loading && (
        <Alert>
          <AlertDescription>No posts found.</AlertDescription>
        </Alert>
      )}

      {posts.map((post) => (
        <Card
          key={post.id}
          className="cursor-pointer hover:shadow-lg transition-shadow"
          onClick={() => handlePostClick(post.id)}
        >
          <CardHeader>
            <CardTitle className="text-xl">{post.title}</CardTitle>
            <CardDescription>
              {post.author?.username || 'Unknown'} • {format(new Date(post.created_at), 'MMM dd, yyyy')}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-muted-foreground line-clamp-3">{post.content}</p>
          </CardContent>
          <CardFooter className="flex gap-2">
            {post.tags?.map((tag) => (
              <Badge key={tag.id} variant="secondary">
                {tag.name}
              </Badge>
            ))}
          </CardFooter>
        </Card>
      ))}

      {loading && (
        <div className="space-y-4">
          {[...Array(3)].map((_, index) => (
            <Card key={index}>
              <CardHeader>
                <Skeleton className="h-6 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-4 w-full" />
                <Skeleton className="h-4 w-3/4 mt-2" />
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {!loading && hasMore && (
        <div className="text-center">
          <Button onClick={handleLoadMore} disabled={loading}>
            {loading ? 'Loading...' : 'Load More'}
          </Button>
        </div>
      )}
    </div>
  );
};

export default PostList;