import React from 'react';
import {
  Box, Typography, Card, CardContent, Chip, List, ListItem,
  ListItemText, Divider, Accordion, AccordionSummary, AccordionDetails
} from '@mui/material';
import { ExpandMore, QuestionAnswer, Schedule, CheckCircle } from '@mui/icons-material';

const QuestionPanel = ({ questions }) => {
  const getQuestionTypeColor = (type) => {
    switch (type) {
      case 'technical_depth': return 'primary';
      case 'clarity': return 'secondary';
      case 'originality': return 'success';
      case 'implementation': return 'warning';
      case 'follow_up': return 'info';
      default: return 'default';
    }
  };

  const getQuestionTypeIcon = (type) => {
    switch (type) {
      case 'technical_depth': return '🔬';
      case 'clarity': return '💬';
      case 'originality': return '💡';
      case 'implementation': return '⚙️';
      case 'follow_up': return '🔄';
      default: return '❓';
    }
  };

  if (!questions || questions.length === 0) {
    return (
      <Box textAlign="center" py={4}>
        <QuestionAnswer sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
        <Typography variant="h6" color="textSecondary" gutterBottom>
          No questions asked yet
        </Typography>
        <Typography variant="body2" color="textSecondary">
          Questions will appear here as the AI interviewer engages with the student
        </Typography>
      </Box>
    );
  }

  return (
    <Box>
      <Box display="flex" alignItems="center" gap={1} mb={2}>
        <QuestionAnswer color="primary" />
        <Typography variant="h6">
          Interview Questions ({questions.length})
        </Typography>
      </Box>

      <List>
        {questions.map((question, index) => (
          <ListItem key={index} sx={{ px: 0, py: 1 }}>
            <Card sx={{ width: '100%', mb: 1 }}>
              <CardContent sx={{ pb: '16px !important' }}>
                {/* Question Header */}
                <Box display="flex" alignItems="center" gap={1} mb={1}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Q{index + 1}
                  </Typography>
                  <Chip
                    label={`${getQuestionTypeIcon(question.question_type)} ${question.question_type?.replace('_', ' ').toUpperCase()}`}
                    color={getQuestionTypeColor(question.question_type)}
                    size="small"
                  />
                </Box>

                {/* Question Text */}
                <Typography variant="body1" paragraph sx={{ mb: 2 }}>
                  {question.question}
                </Typography>

                {/* Question Metadata */}
                <Box display="flex" gap={1} flexWrap="wrap" mb={1}>
                  <Chip
                    label={`Asked: ${question.timestamp || 'Now'}`}
                    size="small"
                    variant="outlined"
                    icon={<Schedule />}
                  />
                  {question.answered && (
                    <Chip
                      label="Answered"
                      size="small"
                      color="success"
                      icon={<CheckCircle />}
                    />
                  )}
                </Box>

                {/* Expected Keywords */}
                {question.expected_keywords && question.expected_keywords.length > 0 && (
                  <Box mb={1}>
                    <Typography variant="caption" color="textSecondary" sx={{ mb: 0.5, display: 'block' }}>
                      Expected Keywords:
                    </Typography>
                    <Box display="flex" gap={0.5} flexWrap="wrap">
                      {question.expected_keywords.map((keyword, idx) => (
                        <Chip
                          key={idx}
                          label={keyword}
                          size="small"
                          variant="filled"
                          sx={{ backgroundColor: 'primary.light', color: 'white' }}
                        />
                      ))}
                    </Box>
                  </Box>
                )}

                {/* Rationale */}
                {question.rationale && (
                  <Accordion sx={{ mt: 1, boxShadow: 'none', '&:before': { display: 'none' } }}>
                    <AccordionSummary expandIcon={<ExpandMore />}>
                      <Typography variant="caption" color="primary">
                        Why this question? (AI Rationale)
                      </Typography>
                    </AccordionSummary>
                    <AccordionDetails sx={{ pt: 0 }}>
                      <Typography variant="body2" color="textSecondary">
                        {question.rationale}
                      </Typography>
                    </AccordionDetails>
                  </Accordion>
                )}
              </CardContent>
            </Card>
          </ListItem>
        ))}
      </List>

      {/* Summary Stats */}
      <Box mt={3} p={2} sx={{ backgroundColor: '#f8f9fa', borderRadius: 1 }}>
        <Typography variant="subtitle2" gutterBottom>
          📊 Question Statistics:
        </Typography>
        <Box display="flex" gap={2} flexWrap="wrap">
          <Chip label={`Total: ${questions.length}`} size="small" />
          <Chip
            label={`Answered: ${questions.filter(q => q.answered).length}`}
            size="small"
            color="success"
          />
          <Chip
            label={`Technical: ${questions.filter(q => q.question_type === 'technical_depth').length}`}
            size="small"
            color="primary"
          />
          <Chip
            label={`Follow-ups: ${questions.filter(q => q.question_type === 'follow_up').length}`}
            size="small"
            color="info"
          />
        </Box>
      </Box>

      {/* How it works */}
      <Box mt={2} p={2} sx={{ backgroundColor: '#e8f5e8', borderRadius: 1 }}>
        <Typography variant="subtitle2" color="success.main" gutterBottom>
          🤖 AI Question Generation:
        </Typography>
        <Typography variant="body2" color="textSecondary">
          Questions are generated in real-time based on the student's presentation content,
          previous responses, and the current context. The AI adapts its questioning strategy
          to test technical depth, clarity, originality, and implementation understanding.
        </Typography>
      </Box>
    </Box>
  );
};

export default QuestionPanel;
