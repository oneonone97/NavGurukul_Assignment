import React, { useState, useEffect } from 'react';
import {
  Grid, Card, CardContent, Typography, Button, Dialog, DialogTitle,
  DialogContent, TextField, DialogActions, Chip, Box
} from '@mui/material';
import { Add as AddIcon, PlayArrow as PlayIcon, Assessment as ReportIcon } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const Dashboard = () => {
  const [sessions, setSessions] = useState([]);
  const [open, setOpen] = useState(false);
  const [newSession, setNewSession] = useState({ studentName: '', projectTitle: '' });
  const navigate = useNavigate();

  useEffect(() => {
    fetchSessions();
  }, []);

  const fetchSessions = async () => {
    try {
      // Mock data for now - in real implementation, fetch from API
      setSessions([
        {
          id: 'session-1',
          studentName: 'Alice Johnson',
          projectTitle: 'Machine Learning Image Classifier',
          status: 'completed',
          startTime: '2025-12-06T10:00:00Z',
          score: 8.5
        },
        {
          id: 'session-2',
          studentName: 'Bob Smith',
          projectTitle: 'React E-commerce App',
          status: 'in_progress',
          startTime: '2025-12-06T11:30:00Z'
        }
      ]);
    } catch (error) {
      console.error('Error fetching sessions:', error);
    }
  };

  const handleCreateSession = async () => {
    if (!newSession.studentName || !newSession.projectTitle) return;

    try {
      const response = await axios.post('/api/sessions', newSession);
      setSessions([...sessions, {
        id: response.data.session_id,
        studentName: newSession.studentName,
        projectTitle: newSession.projectTitle,
        status: 'waiting',
        startTime: new Date().toISOString()
      }]);
      setNewSession({ studentName: '', projectTitle: '' });
      setOpen(false);
    } catch (error) {
      console.error('Error creating session:', error);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed': return 'success';
      case 'in_progress': return 'primary';
      case 'waiting': return 'warning';
      default: return 'default';
    }
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'completed': return 'Completed';
      case 'in_progress': return 'In Progress';
      case 'waiting': return 'Waiting';
      default: return status;
    }
  };

  return (
    <div>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          Interview Dashboard
        </Typography>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpen(true)}
          size="large"
        >
          New Interview
        </Button>
      </Box>

      <Grid container spacing={3}>
        {/* Stats Cards */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Sessions
              </Typography>
              <Typography variant="h3">
                {sessions.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Completed
              </Typography>
              <Typography variant="h3">
                {sessions.filter(s => s.status === 'completed').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                In Progress
              </Typography>
              <Typography variant="h3">
                {sessions.filter(s => s.status === 'in_progress').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Average Score
              </Typography>
              <Typography variant="h3">
                {sessions.length > 0
                  ? (sessions.filter(s => s.score).reduce((acc, s) => acc + s.score, 0) /
                     sessions.filter(s => s.score).length).toFixed(1)
                  : '0.0'
                }
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Sessions List */}
        <Grid item xs={12}>
          <Typography variant="h5" component="h2" gutterBottom>
            Recent Sessions
          </Typography>
          <Grid container spacing={2}>
            {sessions.map((session) => (
              <Grid item xs={12} md={6} lg={4} key={session.id}>
                <Card>
                  <CardContent>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                      <Typography variant="h6" component="h3">
                        {session.studentName}
                      </Typography>
                      <Chip
                        label={getStatusText(session.status)}
                        color={getStatusColor(session.status)}
                        size="small"
                      />
                    </Box>

                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      {session.projectTitle}
                    </Typography>

                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      Started: {new Date(session.startTime).toLocaleString()}
                    </Typography>

                    {session.score && (
                      <Typography variant="body2" color="primary">
                        Score: {session.score}/10
                      </Typography>
                    )}

                    <Box mt={2} display="flex" gap={1}>
                      {session.status === 'waiting' && (
                        <Button
                          variant="contained"
                          size="small"
                          startIcon={<PlayIcon />}
                          onClick={() => navigate(`/interviewer?session=${session.id}`)}
                        >
                          Start
                        </Button>
                      )}

                      {session.status === 'in_progress' && (
                        <Button
                          variant="outlined"
                          size="small"
                          onClick={() => navigate(`/interviewer?session=${session.id}`)}
                        >
                          Monitor
                        </Button>
                      )}

                      {session.status === 'completed' && (
                        <Button
                          variant="outlined"
                          size="small"
                          startIcon={<ReportIcon />}
                          onClick={() => navigate(`/reports?session=${session.id}`)}
                        >
                          View Report
                        </Button>
                      )}
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Grid>
      </Grid>

      {/* Create Session Dialog */}
      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Create New Interview Session</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Student Name"
            fullWidth
            variant="outlined"
            value={newSession.studentName}
            onChange={(e) => setNewSession({ ...newSession, studentName: e.target.value })}
          />
          <TextField
            margin="dense"
            label="Project Title"
            fullWidth
            variant="outlined"
            value={newSession.projectTitle}
            onChange={(e) => setNewSession({ ...newSession, projectTitle: e.target.value })}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={handleCreateSession} variant="contained">
            Create Session
          </Button>
        </DialogActions>
      </Dialog>
    </div>
  );
};

export default Dashboard;
