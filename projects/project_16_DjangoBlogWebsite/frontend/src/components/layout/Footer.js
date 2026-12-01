import React from 'react';
import { Box, Typography, Link } from '@mui/material';

const Footer = () => {
  return (
    <Box
      component="footer"
      sx={{
        backgroundColor: 'background.paper',
        py: 6,
      }}
    >
      <Box
        sx={{
          maxWidth: 1200,
          mx: 'auto',
          px: 2,
        }}
      >
        <Typography variant="h6" align="center" gutterBottom>
          Simple Blog
        </Typography>
        <Typography
          variant="subtitle1"
          align="center"
          color="text.secondary"
          component="p"
        >
          A simple Django blog website with models and views.
        </Typography>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'center',
            pt: 3,
          }}
        >
          <Link
            color="text.secondary"
            href="#"
            sx={{ mx: 2 }}
          >
            Privacy Policy
          </Link>
          <Link
            color="text.secondary"
            href="#"
            sx={{ mx: 2 }}
          >
            Terms of Service
          </Link>
          <Link
            color="text.secondary"
            href="#"
            sx={{ mx: 2 }}
          >
            Contact Us
          </Link>
        </Box>
      </Box>
    </Box>
  );
};

export default Footer;