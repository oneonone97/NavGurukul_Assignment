import React, { useState, useEffect } from 'react';
import {
  Box, Typography, Card, CardContent, Grid, Chip, Button,
  Table, TableBody, TableCell, TableContainer, TableHead,
  TableRow, Paper, Alert, LinearProgress
} from '@mui/material';
import { Assessment, Download, Share, Print } from '@mui/icons-material';
import { useSearchParams } from 'react-router-dom';

const Reports = () => {
  const [searchParams] = useSearchParams();
  const sessionId = searchParams.get('session');
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (sessionId) {
      fetchReport();
    }
  }, [sessionId]);

  const fetchReport = async () => {
    try {
      // Mock data for demonstration
      setTimeout(() => {
        setReport({
          session_id: sessionId,
          student_name: "Alice Johnson",
          project_title: "Machine Learning Image Classifier",
          duration: 1800, // 30 minutes
          total_questions: 8,
          average_response_time: 95,
          scores: {
            technical_depth: 8.5,
            clarity: 7.8,
            originality: 8.2,
            implementation: 8.0,
            overall: 8.1
          },
          grade: "B",
          strengths: [
            "Strong technical understanding of ML algorithms",
            "Clear explanation of complex concepts",
            "Good practical implementation knowledge"
          ],
          areas_for_improvement: [
            "Could provide more detailed code examples",
            "Consider exploring more advanced ML techniques"
          ],
          question_summary: [
            { question: "Explain your approach to data preprocessing", type: "technical_depth", response_length: 85, has_evaluation: true },
            { question: "How did you handle overfitting?", type: "implementation", response_length: 120, has_evaluation: true },
            { question: "What makes your solution unique?", type: "originality", response_length: 95, has_evaluation: true }
          ]
        });
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching report:', error);
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 8) return '#4caf50';
    if (score >= 6) return '#ff9800';
    return '#f44336';
  };

  const getGradeColor = (grade) => {
    switch (grade) {
      case 'A': return 'success';
      case 'B': return 'primary';
      case 'C': return 'warning';
      case 'D': return 'orange';
      case 'F': return 'error';
      default: return 'default';
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <Box textAlign="center">
          <Typography variant="h6" gutterBottom>Loading Report...</Typography>
          <LinearProgress sx={{ width: 300, mt: 2 }} />
        </Box>
      </Box>
    );
  }

  if (!report) {
    return (
      <Box textAlign="center" py={4}>
        <Assessment sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
        <Typography variant="h6" color="textSecondary" gutterBottom>
          Report not found
        </Typography>
        <Typography variant="body2" color="textSecondary">
          The requested interview report could not be found.
        </Typography>
      </Box>
    );
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          Interview Report
        </Typography>
        <Box display="flex" gap={1}>
          <Button variant="outlined" startIcon={<Print />}>
            Print
          </Button>
          <Button variant="outlined" startIcon={<Share />}>
            Share
          </Button>
          <Button variant="contained" startIcon={<Download />}>
            Download PDF
          </Button>
        </Box>
      </Box>

      {/* Header Info */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Student Information
              </Typography>
              <Typography><strong>Name:</strong> {report.student_name}</Typography>
              <Typography><strong>Project:</strong> {report.project_title}</Typography>
              <Typography><strong>Session ID:</strong> {report.session_id}</Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Session Summary
              </Typography>
              <Typography><strong>Duration:</strong> {Math.round(report.duration / 60)} minutes</Typography>
              <Typography><strong>Questions Asked:</strong> {report.total_questions}</Typography>
              <Typography><strong>Average Response Time:</strong> {report.average_response_time} seconds</Typography>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Overall Score */}
      <Card sx={{ mb: 3, backgroundColor: 'primary.main', color: 'white' }}>
        <CardContent>
          <Box textAlign="center">
            <Typography variant="h2" component="div" sx={{ mb: 1 }}>
              {report.scores.overall}/10
            </Typography>
            <Typography variant="h5" gutterBottom>
              Overall Performance Score
            </Typography>
            <Chip
              label={`Grade: ${report.grade}`}
              color={getGradeColor(report.grade)}
              sx={{ color: 'white', borderColor: 'white' }}
            />
          </Box>
        </CardContent>
      </Card>

      {/* Detailed Scores */}
      <Typography variant="h5" gutterBottom sx={{ mt: 4 }}>
        Detailed Evaluation Scores
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        {Object.entries(report.scores).filter(([key]) => key !== 'overall').map(([criteria, score]) => (
          <Grid item xs={12} sm={6} md={3} key={criteria}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom sx={{ textTransform: 'capitalize' }}>
                  {criteria.replace('_', ' ')}
                </Typography>
                <Typography variant="h4" sx={{ color: getScoreColor(score), mb: 1 }}>
                  {score}/10
                </Typography>
                <LinearProgress
                  variant="determinate"
                  value={score * 10}
                  sx={{
                    height: 8,
                    borderRadius: 4,
                    '& .MuiLinearProgress-bar': {
                      backgroundColor: getScoreColor(score)
                    }
                  }}
                />
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Strengths and Improvements */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="success.main" gutterBottom>
                ✅ Strengths
              </Typography>
              {report.strengths.map((strength, index) => (
                <Typography key={index} variant="body1" paragraph>
                  • {strength}
                </Typography>
              ))}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="warning.main" gutterBottom>
                📈 Areas for Improvement
              </Typography>
              {report.areas_for_improvement.map((area, index) => (
                <Typography key={index} variant="body1" paragraph>
                  • {area}
                </Typography>
              ))}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Question Summary */}
      <Typography variant="h5" gutterBottom>
        Question-by-Question Analysis
      </Typography>

      <TableContainer component={Paper} sx={{ mb: 4 }}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Question</TableCell>
              <TableCell>Type</TableCell>
              <TableCell>Response Length</TableCell>
              <TableCell>Evaluation</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {report.question_summary.map((question, index) => (
              <TableRow key={index}>
                <TableCell>
                  <Typography variant="body2" sx={{ maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {question.question}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Chip
                    label={question.type.replace('_', ' ')}
                    size="small"
                    color="primary"
                    variant="outlined"
                  />
                </TableCell>
                <TableCell>{question.response_length} words</TableCell>
                <TableCell>
                  {question.has_evaluation ? (
                    <Chip label="Evaluated" color="success" size="small" />
                  ) : (
                    <Chip label="Pending" color="warning" size="small" />
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Recommendations */}
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="subtitle1" gutterBottom>
          💡 Recommendations for Student:
        </Typography>
        <Typography variant="body2">
          Based on this evaluation, the student demonstrates strong technical skills but could benefit from
          more focus on advanced implementation details and creative problem-solving approaches.
          Consider recommending additional coursework in software architecture and design patterns.
        </Typography>
      </Alert>

      {/* Footer */}
      <Box textAlign="center" py={3} sx={{ borderTop: 1, borderColor: 'divider' }}>
        <Typography variant="body2" color="textSecondary">
          Report generated by AI Interviewer on {new Date().toLocaleDateString()}
        </Typography>
      </Box>
    </Box>
  );
};

export default Reports;
