import React, { useEffect, useRef } from 'react';
import { Box, Typography, Paper, Chip } from '@mui/material';
import { Mic, VolumeUp, Lightbulb } from '@mui/icons-material';

const TranscriptionPanel = ({ transcription }) => {
  const transcriptionRef = useRef(null);

  useEffect(() => {
    // Auto-scroll to bottom when new transcription arrives
    if (transcriptionRef.current) {
      transcriptionRef.current.scrollTop = transcriptionRef.current.scrollHeight;
    }
  }, [transcription]);

  return (
    <Box>
      <Box display="flex" alignItems="center" gap={1} mb={2}>
        <Mic color="primary" />
        <Typography variant="h6">
          Live Transcription
        </Typography>
        <Chip
          label={transcription ? "Active" : "Waiting"}
          color={transcription ? "success" : "warning"}
          size="small"
        />
      </Box>

      {!transcription && (
        <Box textAlign="center" py={4}>
          <VolumeUp sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="textSecondary" gutterBottom>
            Listening for speech...
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Student responses will appear here in real-time
          </Typography>
        </Box>
      )}

      {transcription && (
        <Paper
          ref={transcriptionRef}
          sx={{
            p: 2,
            backgroundColor: '#fafafa',
            maxHeight: '400px',
            overflow: 'auto',
            fontFamily: 'monospace'
          }}
        >
          <Typography
            variant="body1"
            sx={{
              lineHeight: 1.6,
              whiteSpace: 'pre-wrap',
              wordWrap: 'break-word'
            }}
          >
            {transcription}
          </Typography>

          {/* Live indicator */}
          <Box
            sx={{
              position: 'absolute',
              top: 10,
              right: 10,
              width: 8,
              height: 8,
              borderRadius: '50%',
              backgroundColor: '#4caf50',
              animation: 'pulse 2s infinite'
            }}
          />
        </Paper>
      )}

      {/* Transcription stats */}
      {transcription && (
        <Box mt={2} display="flex" gap={2} flexWrap="wrap">
          <Chip
            label={`Words: ${transcription.split(' ').length}`}
            size="small"
            variant="outlined"
          />
          <Chip
            label={`Characters: ${transcription.length}`}
            size="small"
            variant="outlined"
          />
          <Chip
            label={`Sentences: ${transcription.split(/[.!?]+/).filter(s => s.trim()).length}`}
            size="small"
            variant="outlined"
          />
        </Box>
      )}

      {/* Instructions */}
      <Box mt={3} p={2} sx={{ backgroundColor: '#e3f2fd', borderRadius: 1 }}>
        <Box display="flex" alignItems="center" gap={1} mb={1}>
          <Lightbulb color="primary" />
          <Typography variant="subtitle2" color="primary">
            How it works:
          </Typography>
        </Box>
        <Typography variant="body2" color="textSecondary">
          The AI listens to the student's responses and converts speech to text in real-time.
          This transcription is used to evaluate responses and generate follow-up questions.
        </Typography>
      </Box>

      <style jsx>{`
        @keyframes pulse {
          0% {
            transform: scale(0.95);
            box-shadow: 0 0 0 0 rgba(76, 175, 80, 0.7);
          }

          70% {
            transform: scale(1);
            box-shadow: 0 0 0 10px rgba(76, 175, 80, 0);
          }

          100% {
            transform: scale(0.95);
            box-shadow: 0 0 0 0 rgba(76, 175, 80, 0);
          }
        }
      `}</style>
    </Box>
  );
};

export default TranscriptionPanel;
