import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Container, Row, Col, Card, Button, Spinner, Alert } from 'react-bootstrap';

const HomePage = () => {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [authenticated, setAuthenticated] = useState(false);

  useEffect(() => {
    const fetchPosts = async () => {
      try {
        const response = await axios.get('/api/posts/');
        setPosts(response.data);
        setLoading(false);
      } catch (err) {
        setError('Failed to fetch posts');
        setLoading(false);
      }
    };

    const checkAuth = async () => {
      try {
        const response = await axios.get('/api/auth/check/');
        setAuthenticated(response.data.authenticated);
      } catch (err) {
        setAuthenticated(false);
      }
    };

    fetchPosts();
    checkAuth();
  }, []);

  if (loading) {
    return (
      <Container className="mt-5">
        <Spinner animation="border" role="status">
          <span className="visually-hidden">Loading...</span>
        </Spinner>
      </Container>
    );
  }

  if (error) {
    return (
      <Container className="mt-5">
        <Alert variant="danger">{error}</Alert>
      </Container>
    );
  }

  return (
    <Container className="mt-4">
      <h1 className="mb-4">Blog Posts</h1>
      {authenticated && (
        <div className="mb-4">
          <Link to="/posts/new" className="btn btn-primary">
            Create New Post
          </Link>
        </div>
      )}
      <Row>
        {posts.length > 0 ? (
          posts.map((post) => (
            <Col key={post.id} md={6} lg={4} className="mb-4">
              <Card>
                <Card.Body>
                  <Card.Title>{post.title}</Card.Title>
                  <Card.Subtitle className="mb-2 text-muted">
                    By {post.author} on {new Date(post.created_at).toLocaleDateString()}
                  </Card.Subtitle>
                  <Card.Text>{post.excerpt}</Card.Text>
                  <Link to={`/posts/${post.id}`} className="btn btn-primary">
                    Read More
                  </Link>
                </Card.Body>
              </Card>
            </Col>
          ))
        ) : (
          <Col>
            <Alert variant="info">No posts available</Alert>
          </Col>
        )}
      </Row>
    </Container>
  );
};

export default HomePage;