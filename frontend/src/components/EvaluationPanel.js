import React from 'react';
import {
  Box, Typography, Card, CardContent, LinearProgress, Chip,
  Grid, Alert, Accordion, AccordionSummary, AccordionDetails
} from '@mui/material';
import { ExpandMore, Assessment, Star, TrendingUp } from '@mui/icons-material';

const EvaluationPanel = ({ evaluation }) => {
  if (!evaluation) {
    return (
      <Box textAlign="center" py={4}>
        <Assessment sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
        <Typography variant="h6" color="textSecondary" gutterBottom>
          No evaluation available yet
        </Typography>
        <Typography variant="body2" color="textSecondary">
          Evaluation results will appear here after questions are answered
        </Typography>
      </Box>
    );
  }

  const getGradeColor = (score) => {
    if (score >= 9) return 'success';
    if (score >= 8) return 'primary';
    if (score >= 7) return 'warning';
    if (score >= 6) return 'orange';
    return 'error';
  };

  const getScoreColor = (score) => {
    if (score >= 8) return '#4caf50';
    if (score >= 6) return '#ff9800';
    return '#f44336';
  };

  const evaluationCriteria = [
    {
      key: 'technical_depth',
      label: 'Technical Depth',
      score: evaluation.technical_depth_score || 0,
      weight: '30%'
    },
    {
      key: 'clarity',
      label: 'Clarity of Explanation',
      score: evaluation.clarity_score || 0,
      weight: '25%'
    },
    {
      key: 'originality',
      label: 'Originality',
      score: evaluation.originality_score || 0,
      weight: '25%'
    },
    {
      key: 'implementation',
      label: 'Implementation Understanding',
      score: evaluation.implementation_score || 0,
      weight: '20%'
    }
  ];

  return (
    <Box>
      <Box display="flex" alignItems="center" gap={1} mb={3}>
        <Assessment color="primary" />
        <Typography variant="h6">
          Evaluation Results
        </Typography>
        <Chip
          label={`Grade: ${evaluation.grade || 'N/A'}`}
          color={getGradeColor(evaluation.overall_score || 0)}
        />
      </Box>

      {/* Overall Score */}
      <Card sx={{ mb: 3, backgroundColor: 'primary.main', color: 'white' }}>
        <CardContent>
          <Box textAlign="center">
            <Typography variant="h3" component="div" sx={{ mb: 1 }}>
              {evaluation.overall_score?.toFixed(1) || '0.0'}/10
            </Typography>
            <Typography variant="h6">
              Overall Performance Score
            </Typography>
            <Box mt={1}>
              <LinearProgress
                variant="determinate"
                value={(evaluation.overall_score || 0) * 10}
                sx={{
                  height: 8,
                  backgroundColor: 'rgba(255,255,255,0.3)',
                  '& .MuiLinearProgress-bar': {
                    backgroundColor: 'white'
                  }
                }}
              />
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* Individual Criteria Scores */}
      <Typography variant="h6" gutterBottom>
        Detailed Scores by Criteria
      </Typography>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        {evaluationCriteria.map((criteria) => (
          <Grid item xs={12} sm={6} key={criteria.key}>
            <Card>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                  <Typography variant="subtitle1">
                    {criteria.label}
                  </Typography>
                  <Chip
                    label={criteria.weight}
                    size="small"
                    variant="outlined"
                  />
                </Box>

                <Box display="flex" alignItems="center" gap={1} mb={1}>
                  <Typography variant="h5" sx={{ color: getScoreColor(criteria.score) }}>
                    {criteria.score.toFixed(1)}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    /10
                  </Typography>
                </Box>

                <LinearProgress
                  variant="determinate"
                  value={criteria.score * 10}
                  sx={{
                    height: 6,
                    borderRadius: 3,
                    backgroundColor: '#e0e0e0',
                    '& .MuiLinearProgress-bar': {
                      backgroundColor: getScoreColor(criteria.score)
                    }
                  }}
                />
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Strengths and Improvements */}
      {(evaluation.strengths?.length > 0 || evaluation.areas_for_improvement?.length > 0) && (
        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" gutterBottom>
            Feedback Summary
          </Typography>

          {evaluation.strengths?.length > 0 && (
            <Alert severity="success" sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                ✅ Strengths:
              </Typography>
              <ul style={{ margin: 0, paddingLeft: '20px' }}>
                {evaluation.strengths.map((strength, index) => (
                  <li key={index}>
                    <Typography variant="body2">{strength}</Typography>
                  </li>
                ))}
              </ul>
            </Alert>
          )}

          {evaluation.areas_for_improvement?.length > 0 && (
            <Alert severity="warning">
              <Typography variant="subtitle2" gutterBottom>
                📈 Areas for Improvement:
              </Typography>
              <ul style={{ margin: 0, paddingLeft: '20px' }}>
                {evaluation.areas_for_improvement.map((area, index) => (
                  <li key={index}>
                    <Typography variant="body2">{area}</Typography>
                  </li>
                ))}
              </ul>
            </Alert>
          )}
        </Box>
      )}

      {/* Detailed Evaluation Text */}
      {evaluation.evaluation_text && (
        <Accordion sx={{ boxShadow: 'none', '&:before': { display: 'none' } }}>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Typography variant="subtitle1">
              📋 Detailed Evaluation Report
            </Typography>
          </AccordionSummary>
          <AccordionDetails>
            <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
              {evaluation.evaluation_text}
            </Typography>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Session Statistics */}
      <Box mt={3} p={2} sx={{ backgroundColor: '#f8f9fa', borderRadius: 1 }}>
        <Typography variant="subtitle2" gutterBottom>
          📊 Session Statistics:
        </Typography>
        <Grid container spacing={1}>
          <Grid item xs={6} sm={3}>
            <Typography variant="body2">
              Questions: {evaluation.question_count || 0}
            </Typography>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Typography variant="body2">
              Duration: {evaluation.duration ? `${Math.round(evaluation.duration / 60)}min` : 'N/A'}
            </Typography>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Typography variant="body2">
              Avg Response: {evaluation.average_response_time ? `${Math.round(evaluation.average_response_time)}s` : 'N/A'}
            </Typography>
          </Grid>
          <Grid item xs={6} sm={3}>
            <Typography variant="body2">
              Completion: {evaluation.question_count ? '100%' : '0%'}
            </Typography>
          </Grid>
        </Grid>
      </Box>

      {/* How Evaluation Works */}
      <Box mt={2} p={2} sx={{ backgroundColor: '#e3f2fd', borderRadius: 1 }}>
        <Typography variant="subtitle2" color="primary" gutterBottom>
          🧠 How AI Evaluation Works:
        </Typography>
        <Typography variant="body2" color="textSecondary">
          The AI evaluates responses based on technical accuracy, explanation clarity,
          creative thinking, and practical understanding. Scores are weighted to reflect
          the importance of each criterion in assessing overall interview performance.
        </Typography>
      </Box>
    </Box>
  );
};

export default EvaluationPanel;
