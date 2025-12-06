import React from 'react';
import { Box, Typography, Chip, Card, CardContent, Grid } from '@mui/material';
import { Code, Slideshow, Image, TextFields, Web } from '@mui/icons-material';

const ContentMonitor = ({ content }) => {
  if (!content) {
    return (
      <Box textAlign="center" py={4}>
        <Typography variant="h6" color="textSecondary">
          Waiting for content detection...
        </Typography>
        <Typography variant="body2" color="textSecondary" mt={1}>
          Content will appear here as the student presents
        </Typography>
      </Box>
    );
  }

  const getContentIcon = (type) => {
    switch (type) {
      case 'code': return <Code color="primary" />;
      case 'slides': return <Slideshow color="secondary" />;
      case 'diagram': return <Image color="success" />;
      case 'ui_interface': return <Web color="warning" />;
      default: return <TextFields />;
    }
  };

  const getContentColor = (type) => {
    switch (type) {
      case 'code': return 'primary';
      case 'slides': return 'secondary';
      case 'diagram': return 'success';
      case 'ui_interface': return 'warning';
      default: return 'default';
    }
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Content Analysis
      </Typography>

      {/* Current Content Type */}
      <Box display="flex" alignItems="center" gap={1} mb={2}>
        {getContentIcon(content.content_type)}
        <Chip
          label={content.content_type?.replace('_', ' ').toUpperCase() || 'UNKNOWN'}
          color={getContentColor(content.content_type)}
          size="small"
        />
        <Typography variant="body2" color="textSecondary">
          Confidence: {Math.round((content.confidence || 0) * 100)}%
        </Typography>
      </Box>

      {/* Description */}
      {content.description && (
        <Typography variant="body1" paragraph>
          {content.description}
        </Typography>
      )}

      {/* Extracted Text */}
      {content.text && (
        <Card sx={{ mb: 2 }}>
          <CardContent>
            <Typography variant="subtitle2" gutterBottom>
              Extracted Text:
            </Typography>
            <Typography
              variant="body2"
              sx={{
                backgroundColor: '#f5f5f5',
                p: 1,
                borderRadius: 1,
                fontFamily: 'monospace',
                maxHeight: '200px',
                overflow: 'auto'
              }}
            >
              {content.text.length > 500
                ? `${content.text.substring(0, 500)}...`
                : content.text
              }
            </Typography>
          </CardContent>
        </Card>
      )}

      {/* Key Elements */}
      {content.key_elements && content.key_elements.length > 0 && (
        <Box>
          <Typography variant="subtitle2" gutterBottom>
            Key Elements Detected:
          </Typography>
          <Grid container spacing={1}>
            {content.key_elements.slice(0, 6).map((element, index) => (
              <Grid item xs={12} sm={6} key={index}>
                <Chip
                  label={element.length > 30 ? `${element.substring(0, 30)}...` : element}
                  variant="outlined"
                  size="small"
                  sx={{ width: '100%', justifyContent: 'flex-start' }}
                />
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {/* Content Type Specific Info */}
      {content.content_type === 'code' && (
        <Box mt={2} p={2} sx={{ backgroundColor: '#f8f9fa', borderRadius: 1 }}>
          <Typography variant="subtitle2" color="primary" gutterBottom>
            💡 AI Insight:
          </Typography>
          <Typography variant="body2">
            Code detected! The system will generate technical questions about algorithms,
            implementation details, and best practices.
          </Typography>
        </Box>
      )}

      {content.content_type === 'slides' && (
        <Box mt={2} p={2} sx={{ backgroundColor: '#f8f9fa', borderRadius: 1 }}>
          <Typography variant="subtitle2" color="secondary" gutterBottom>
            💡 AI Insight:
          </Typography>
          <Typography variant="body2">
            Presentation slides detected! Questions will focus on conceptual understanding
            and ability to explain ideas clearly.
          </Typography>
        </Box>
      )}

      {content.content_type === 'diagram' && (
        <Box mt={2} p={2} sx={{ backgroundColor: '#f8f9fa', borderRadius: 1 }}>
          <Typography variant="subtitle2" color="success.main" gutterBottom>
            💡 AI Insight:
          </Typography>
          <Typography variant="body2">
            Visual diagram detected! The system will ask about design decisions,
            architecture choices, and technical implementation.
          </Typography>
        </Box>
      )}
    </Box>
  );
};

export default ContentMonitor;
