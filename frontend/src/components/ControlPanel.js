import React, { useState } from 'react';
import {
  Box, Typography, Button, Card, CardContent, Chip, TextField,
  Dialog, DialogTitle, DialogContent, DialogActions, Alert
} from '@mui/material';
import {
  PlayArrow, Stop, Pause, SkipNext, Message, Settings,
  VolumeUp, VolumeOff, Videocam, VideocamOff
} from '@mui/icons-material';

const ControlPanel = ({ session, status, onSendMessage }) => {
  const [manualQuestion, setManualQuestion] = useState('');
  const [openDialog, setOpenDialog] = useState(false);
  const [micEnabled, setMicEnabled] = useState(true);
  const [cameraEnabled, setCameraEnabled] = useState(true);

  const handleManualQuestion = () => {
    if (manualQuestion.trim()) {
      onSendMessage('manual_question', { question: manualQuestion.trim() });
      setManualQuestion('');
      setOpenDialog(false);
    }
  };

  const getStatusActions = () => {
    switch (status) {
      case 'waiting':
        return [
          { label: 'START INTERVIEW', icon: <PlayArrow />, action: 'start', color: 'success' },
        ];
      case 'presenting':
      case 'questioning':
      case 'answering':
        return [
          { label: 'Pause', icon: <Pause />, action: 'pause', color: 'warning' },
          { label: 'Stop Interview', icon: <Stop />, action: 'stop', color: 'error' },
          { label: 'Skip to Next', icon: <SkipNext />, action: 'skip', color: 'primary' },
        ];
      case 'paused':
        return [
          { label: 'Resume', icon: <PlayArrow />, action: 'resume', color: 'success' },
          { label: 'Stop Interview', icon: <Stop />, action: 'stop', color: 'error' },
        ];
      case 'completed':
        return [
          { label: 'View Report', icon: <Message />, action: 'report', color: 'info' },
        ];
      default:
        return [];
    }
  };

  const handleAction = (action) => {
    switch (action) {
      case 'start':
        // This would be handled by the parent component
        break;
      case 'pause':
        onSendMessage('command', { command: 'pause_interview' });
        break;
      case 'resume':
        onSendMessage('command', { command: 'resume_interview' });
        break;
      case 'stop':
        // This would be handled by the parent component
        break;
      case 'skip':
        onSendMessage('command', { command: 'skip_question' });
        break;
      case 'report':
        // Navigate to reports page
        window.location.href = `/reports?session=${session.id}`;
        break;
    }
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Interview Controls
      </Typography>

      {/* Status Indicator */}
      <Card sx={{ mb: 2 }}>
        <CardContent sx={{ pb: '16px !important' }}>
          <Typography variant="subtitle2" gutterBottom>
            Current Status
          </Typography>
          <Chip
            label={status.charAt(0).toUpperCase() + status.slice(1)}
            color={
              status === 'waiting' ? 'warning' :
              status === 'completed' ? 'success' :
              status === 'presenting' ? 'info' : 'primary'
            }
            sx={{ textTransform: 'capitalize' }}
          />
        </CardContent>
      </Card>

      {/* Action Buttons */}
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Typography variant="subtitle2" gutterBottom>
            Actions
          </Typography>
          <Box display="flex" flexDirection="column" gap={1}>
            {getStatusActions().map((action, index) => (
              <Button
                key={index}
                variant="contained"
                startIcon={action.icon}
                onClick={() => handleAction(action.action)}
                color={action.color}
                fullWidth
              >
                {action.label}
              </Button>
            ))}
          </Box>
        </CardContent>
      </Card>

      {/* Manual Controls */}
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Typography variant="subtitle2" gutterBottom>
            Manual Controls
          </Typography>

          <Box display="flex" flexDirection="column" gap={1}>
            <Button
              variant="outlined"
              startIcon={<Message />}
              onClick={() => setOpenDialog(true)}
              fullWidth
            >
              ASK MANUAL QUESTION
            </Button>

            <Box display="flex" gap={1}>
              <Button
                variant={micEnabled ? "contained" : "outlined"}
                startIcon={micEnabled ? <VolumeUp /> : <VolumeOff />}
                onClick={() => setMicEnabled(!micEnabled)}
                color={micEnabled ? "success" : "error"}
                fullWidth
              >
                {micEnabled ? 'MIC ON' : 'MIC OFF'}
              </Button>

              <Button
                variant={cameraEnabled ? "contained" : "outlined"}
                startIcon={cameraEnabled ? <Videocam /> : <VideocamOff />}
                onClick={() => setCameraEnabled(!cameraEnabled)}
                color={cameraEnabled ? "success" : "error"}
                fullWidth
              >
                {cameraEnabled ? 'SCREEN ON' : 'SCREEN OFF'}
              </Button>
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* Session Info */}
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Typography variant="subtitle2" gutterBottom>
            Session Info
          </Typography>
          <Box sx={{ fontSize: '0.875rem' }}>
            <Box mb={1}>
              <strong>Student:</strong> {session.studentName}
            </Box>
            <Box mb={1}>
              <strong>Project:</strong> {session.projectTitle}
            </Box>
            <Box mb={1}>
              <strong>Started:</strong> {new Date(session.startTime).toLocaleTimeString()}
            </Box>
            <Box>
              <strong>Duration:</strong> {
                Math.floor((new Date() - new Date(session.startTime)) / 1000 / 60)
              } minutes
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* System Status */}
      <Card>
        <CardContent>
          <Typography variant="subtitle2" gutterBottom>
            System Status
          </Typography>

          <Box display="flex" flexDirection="column" gap={1}>
            <Box display="flex" alignItems="center" gap={1}>
              <Box
                sx={{
                  width: 8,
                  height: 8,
                  borderRadius: '50%',
                  backgroundColor: micEnabled ? 'success.main' : 'error.main'
                }}
              />
              <Typography variant="body2">
                Speech Recognition: {micEnabled ? 'Active' : 'Disabled'}
              </Typography>
            </Box>

            <Box display="flex" alignItems="center" gap={1}>
              <Box
                sx={{
                  width: 8,
                  height: 8,
                  borderRadius: '50%',
                  backgroundColor: cameraEnabled ? 'success.main' : 'error.main'
                }}
              />
              <Typography variant="body2">
                Screen Capture: {cameraEnabled ? 'Active' : 'Disabled'}
              </Typography>
            </Box>

            <Box display="flex" alignItems="center" gap={1}>
              <Box
                sx={{
                  width: 8,
                  height: 8,
                  borderRadius: '50%',
                  backgroundColor: 'success.main'
                }}
              />
              <Typography variant="body2">
                AI Engine: Active
              </Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>

      {/* Manual Question Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Ask Manual Question</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            margin="dense"
            label="Question"
            fullWidth
            multiline
            rows={3}
            value={manualQuestion}
            onChange={(e) => setManualQuestion(e.target.value)}
            placeholder="Enter your question for the student..."
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button onClick={handleManualQuestion} variant="contained">
            Ask Question
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default ControlPanel;
