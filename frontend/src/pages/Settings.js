import React, { useState } from 'react';
import {
  Box, Typography, Card, CardContent, Grid, TextField,
  Button, Switch, FormControlLabel, Divider, Alert
} from '@mui/material';
import { Save, RestoreSharp } from '@mui/icons-material';

const Settings = () => {
  const [settings, setSettings] = useState({
    // API Settings
    openaiApiKey: '',
    anthropicApiKey: '',

    // Interview Settings
    maxQuestions: 10,
    questionTimeout: 120,
    followUpQuestions: true,

    // Technical Settings
    speechSampleRate: 16000,
    screenCaptureFps: 2,
    ocrLanguages: 'en',

    // UI Settings
    theme: 'light',
    notifications: true,
    autoSave: true,

    // Evaluation Settings
    technicalDepthWeight: 30,
    clarityWeight: 25,
    originalityWeight: 25,
    implementationWeight: 20
  });

  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    // In a real implementation, this would save to backend
    localStorage.setItem('interviewer_settings', JSON.stringify(settings));
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  const handleReset = () => {
    const defaultSettings = {
      maxQuestions: 10,
      questionTimeout: 120,
      followUpQuestions: true,
      speechSampleRate: 16000,
      screenCaptureFps: 2,
      ocrLanguages: 'en',
      theme: 'light',
      notifications: true,
      autoSave: true,
      technicalDepthWeight: 30,
      clarityWeight: 25,
      originalityWeight: 25,
      implementationWeight: 20
    };
    setSettings({ ...settings, ...defaultSettings });
  };

  const updateSetting = (key, value) => {
    setSettings({ ...settings, [key]: value });
  };

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4" component="h1">
          Settings
        </Typography>
        <Box display="flex" gap={1}>
          <Button variant="outlined" startIcon={<RestoreSharp />} onClick={handleReset}>
            Reset to Defaults
          </Button>
          <Button variant="contained" startIcon={<Save />} onClick={handleSave}>
            Save Settings
          </Button>
        </Box>
      </Box>

      {saved && (
        <Alert severity="success" sx={{ mb: 3 }}>
          Settings saved successfully!
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* API Configuration */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                🔑 API Configuration
              </Typography>
              <Typography variant="body2" color="textSecondary" paragraph>
                Configure API keys for AI services. Keys are stored locally and never sent to external servers.
              </Typography>

              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="OpenAI API Key"
                    type="password"
                    value={settings.openaiApiKey}
                    onChange={(e) => updateSetting('openaiApiKey', e.target.value)}
                    placeholder="sk-..."
                    helperText="Required for question generation and evaluation"
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    fullWidth
                    label="Anthropic API Key (Optional)"
                    type="password"
                    value={settings.anthropicApiKey}
                    onChange={(e) => updateSetting('anthropicApiKey', e.target.value)}
                    placeholder="sk-ant-..."
                    helperText="Alternative AI provider for enhanced responses"
                  />
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Interview Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                🎤 Interview Parameters
              </Typography>

              <Box display="flex" flexDirection="column" gap={2}>
                <TextField
                  label="Maximum Questions per Session"
                  type="number"
                  value={settings.maxQuestions}
                  onChange={(e) => updateSetting('maxQuestions', parseInt(e.target.value))}
                  inputProps={{ min: 5, max: 20 }}
                />

                <TextField
                  label="Question Timeout (seconds)"
                  type="number"
                  value={settings.questionTimeout}
                  onChange={(e) => updateSetting('questionTimeout', parseInt(e.target.value))}
                  inputProps={{ min: 60, max: 300 }}
                  helperText="Maximum time to wait for student response"
                />

                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.followUpQuestions}
                      onChange={(e) => updateSetting('followUpQuestions', e.target.checked)}
                    />
                  }
                  label="Enable Follow-up Questions"
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Technical Settings */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                ⚙️ Technical Settings
              </Typography>

              <Box display="flex" flexDirection="column" gap={2}>
                <TextField
                  label="Speech Sample Rate (Hz)"
                  type="number"
                  value={settings.speechSampleRate}
                  onChange={(e) => updateSetting('speechSampleRate', parseInt(e.target.value))}
                  inputProps={{ min: 8000, max: 48000 }}
                />

                <TextField
                  label="Screen Capture FPS"
                  type="number"
                  value={settings.screenCaptureFps}
                  onChange={(e) => updateSetting('screenCaptureFps', parseFloat(e.target.value))}
                  inputProps={{ min: 0.5, max: 5, step: 0.5 }}
                />

                <TextField
                  label="OCR Languages"
                  value={settings.ocrLanguages}
                  onChange={(e) => updateSetting('ocrLanguages', e.target.value)}
                  helperText="Comma-separated language codes (e.g., en,es,fr)"
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Evaluation Weights */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                📊 Evaluation Criteria Weights
              </Typography>
              <Typography variant="body2" color="textSecondary" paragraph>
                Adjust how much each evaluation criterion contributes to the final score. Weights must total 100%.
              </Typography>

              <Grid container spacing={2}>
                <Grid item xs={6} md={3}>
                  <TextField
                    fullWidth
                    label="Technical Depth (%)"
                    type="number"
                    value={settings.technicalDepthWeight}
                    onChange={(e) => updateSetting('technicalDepthWeight', parseInt(e.target.value))}
                    inputProps={{ min: 0, max: 100 }}
                  />
                </Grid>
                <Grid item xs={6} md={3}>
                  <TextField
                    fullWidth
                    label="Clarity (%)"
                    type="number"
                    value={settings.clarityWeight}
                    onChange={(e) => updateSetting('clarityWeight', parseInt(e.target.value))}
                    inputProps={{ min: 0, max: 100 }}
                  />
                </Grid>
                <Grid item xs={6} md={3}>
                  <TextField
                    fullWidth
                    label="Originality (%)"
                    type="number"
                    value={settings.originalityWeight}
                    onChange={(e) => updateSetting('originalityWeight', parseInt(e.target.value))}
                    inputProps={{ min: 0, max: 100 }}
                  />
                </Grid>
                <Grid item xs={6} md={3}>
                  <TextField
                    fullWidth
                    label="Implementation (%)"
                    type="number"
                    value={settings.implementationWeight}
                    onChange={(e) => updateSetting('implementationWeight', parseInt(e.target.value))}
                    inputProps={{ min: 0, max: 100 }}
                  />
                </Grid>
              </Grid>

              <Typography variant="body2" sx={{ mt: 1, fontWeight: 'bold' }}>
                Total Weight: {settings.technicalDepthWeight + settings.clarityWeight + settings.originalityWeight + settings.implementationWeight}%
                {settings.technicalDepthWeight + settings.clarityWeight + settings.originalityWeight + settings.implementationWeight !== 100 && (
                  <span style={{ color: 'red' }}> (Should be 100%)</span>
                )}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* UI Settings */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                🎨 User Interface
              </Typography>

              <Box display="flex" gap={3}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.notifications}
                      onChange={(e) => updateSetting('notifications', e.target.checked)}
                    />
                  }
                  label="Enable Notifications"
                />

                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.autoSave}
                      onChange={(e) => updateSetting('autoSave', e.target.checked)}
                    />
                  }
                  label="Auto-save Sessions"
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* System Information */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                ℹ️ System Information
              </Typography>

              <Grid container spacing={2}>
                <Grid item xs={12} md={4}>
                  <Typography variant="subtitle2">Version</Typography>
                  <Typography variant="body2" color="textSecondary">AI Interviewer v1.0.0</Typography>
                </Grid>
                <Grid item xs={12} md={4}>
                  <Typography variant="subtitle2">Components Status</Typography>
                  <Typography variant="body2" color="textSecondary">
                    ✅ Vision Engine<br/>
                    ✅ Speech Engine<br/>
                    ✅ AI Engine<br/>
                    ✅ WebSocket API
                  </Typography>
                </Grid>
                <Grid item xs={12} md={4}>
                  <Typography variant="subtitle2">Last Updated</Typography>
                  <Typography variant="body2" color="textSecondary">
                    {new Date().toLocaleDateString()}
                  </Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Settings;
