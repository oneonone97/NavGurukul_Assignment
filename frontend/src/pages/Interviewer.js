import React, { useState, useEffect, useRef } from "react";
import {
  Box,
  Typography,
  Button,
  Paper,
  Grid,
  Chip,
  LinearProgress,
  Card,
  CardContent,
  Alert,
  Snackbar,
  Tabs,
  Tab,
} from "@mui/material";
import {
  PlayArrow,
  Stop,
  Pause,
  Assessment,
  Videocam,
  Mic,
  Code,
  Slideshow,
  Image,
  TextFields,
} from "@mui/icons-material";
import { useSearchParams } from "react-router-dom";
import ContentMonitor from "../components/ContentMonitor";
import TranscriptionPanel from "../components/TranscriptionPanel";
import QuestionPanel from "../components/QuestionPanel";
import EvaluationPanel from "../components/EvaluationPanel";
import ControlPanel from "../components/ControlPanel";

const Interviewer = () => {
  const [searchParams] = useSearchParams();
  const sessionId = searchParams.get("session");

  const [session, setSession] = useState(null);
  const [interviewStatus, setInterviewStatus] = useState("waiting"); // waiting, presenting, questioning, answering, evaluating, completed
  const [currentTab, setCurrentTab] = useState(0);
  const [alert, setAlert] = useState({
    open: false,
    message: "",
    severity: "info",
  });
  const [wsConnection, setWsConnection] = useState(null);

  // Real-time data
  const [currentContent, setCurrentContent] = useState(null);
  const [transcription, setTranscription] = useState("");
  const [questions, setQuestions] = useState([]);
  const [evaluation, setEvaluation] = useState(null);

  // Debugging state
  const [debugInfo, setDebugInfo] = useState({
    lastMessageTime: null,
    messageCount: 0,
    pollingActive: false,
    connectionStatus: "disconnected"
  });

  useEffect(() => {
    if (sessionId) {
      initializeSession();
    }
  }, [sessionId]);

  // Start polling when session is available
  useEffect(() => {
    if (session?.id) {
      console.log(`🔄 Starting polling for session: ${session.id}`);
      const cleanupPolling = connectWebSocket();
      return () => {
        if (cleanupPolling) {
          cleanupPolling();
        }
      };
    }
  }, [session?.id]);

  const initializeSession = async () => {
    try {
      console.log("🚀 Starting session initialization...");
      setDebugInfo(prev => ({...prev, connectionStatus: "creating_session"}));

      // First, create the session if it doesn't exist
      console.log("📝 Creating new session...");
      const createResponse = await fetch(`/api/sessions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          studentName: "Alice Johnson",
          projectTitle: "Machine Learning Image Classifier"
        })
      });

      if (!createResponse.ok) {
        const errorText = await createResponse.text();
        console.error(`❌ Session creation failed: ${createResponse.status} - ${errorText}`);
        throw new Error(`Failed to create session: ${createResponse.status} - ${errorText}`);
      }

      const sessionData = await createResponse.json();
      const actualSessionId = sessionData.session_id;
      console.log(`✅ Session created successfully: ${actualSessionId}`);
      setDebugInfo(prev => ({...prev, connectionStatus: "session_created"}));

      // Add small delay to ensure session is fully initialized in backend
      console.log("⏳ Waiting for session initialization...");
      await new Promise(resolve => setTimeout(resolve, 1500));

      console.log("🔌 Attempting to connect to session...");
      setDebugInfo(prev => ({...prev, connectionStatus: "connecting"}));

      // Now connect to the created session
      const connectResponse = await fetch(
        `/api/sessions/${actualSessionId}/connect/interviewer`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
        }
      );

      if (connectResponse.ok) {
        const data = await connectResponse.json();
        console.log("🎉 Interviewer connected successfully:", data);
        setDebugInfo(prev => ({...prev, connectionStatus: "connected"}));

        // Set session data with the actual session ID
        setSession({
          id: actualSessionId,
          studentName: sessionData.student_name,
          projectTitle: sessionData.project_title,
          status: sessionData.status,
          startTime: sessionData.created_at || new Date().toISOString(),
        });

        console.log("📊 Session initialization complete. Starting message polling...");
      } else {
        const errorText = await connectResponse.text();
        console.error(`❌ Connection failed: ${connectResponse.status} - ${errorText}`);
        setDebugInfo(prev => ({...prev, connectionStatus: "connection_failed"}));
        throw new Error(`Failed to connect interviewer: ${connectResponse.status} - ${errorText}`);
      }
    } catch (error) {
      console.error("💥 Session initialization error:", error);
      setDebugInfo(prev => ({...prev, connectionStatus: "initialization_error"}));
      showAlert(`🚨 Session setup failed: ${error.message}`, "error");
    }
  };

  const connectWebSocket = () => {
    // Use HTTP polling instead of WebSocket
    console.log("📡 Starting HTTP polling for real-time communication");
    setWsConnection({ readyState: 1 }); // Mock connected state
    setDebugInfo(prev => ({...prev, pollingActive: true}));
    return startPollingMessages();
  };

  const startPollingMessages = () => {
    // Use session.id if available, otherwise fall back to URL sessionId
    const getCurrentSessionId = () => {
      return session?.id || sessionId;
    };

    let lastTimestamp = null;
    let pollingInterval = 2000; // Start with 2 seconds
    let isActive = true;
    const processedMessageIds = new Set(); // Track processed messages to avoid duplicates

    // Poll for interviewer messages
    const pollInterviewerMessages = async () => {
      if (!isActive) return;

      const currentSessionId = getCurrentSessionId();
      if (!currentSessionId) {
        console.log("⏸️ No session ID available, skipping poll");
        setTimeout(pollInterviewerMessages, pollingInterval);
        return;
      }

      try {
        console.log(`🔄 Polling for messages (session: ${currentSessionId}, interval: ${pollingInterval}ms)...`);
        setDebugInfo(prev => ({...prev, lastMessageTime: new Date().toISOString()}));

        // Only request messages since last timestamp to reduce data transfer
        const url = lastTimestamp
          ? `/api/sessions/${currentSessionId}/messages/interviewer?since=${encodeURIComponent(
              lastTimestamp
            )}`
          : `/api/sessions/${currentSessionId}/messages/interviewer`;

        const response = await fetch(url);
        if (response.ok) {
          const data = await response.json();
          console.log(`📬 Received ${data.messages?.length || 0} messages`);

          if (data.messages && data.messages.length > 0) {
            // Process messages in order, filtering out duplicates
            const newMessages = data.messages.filter((message) => {
              // Create a unique ID for the message (type + timestamp + session_id)
              const messageId = `${message.type}_${message.timestamp}_${message.session_id || ''}`;
              if (processedMessageIds.has(messageId)) {
                console.log(`⏭️ Skipping duplicate message: ${message.type}`);
                return false;
              }
              processedMessageIds.add(messageId);
              return true;
            });

            // Process only new messages
            newMessages.forEach((message) => {
              console.log(`📩 Processing message: ${message.type}`);
              handleWebSocketMessage(message);
              // Update timestamp to the most recent message
              if (message.timestamp && (!lastTimestamp || message.timestamp > lastTimestamp)) {
                lastTimestamp = message.timestamp;
              }
            });

            setDebugInfo(prev => ({
              ...prev,
              messageCount: prev.messageCount + newMessages.length
            }));

            // If we're getting messages frequently, poll more often
            if (data.messages.length > 0) {
              pollingInterval = 1000; // 1 second for active sessions
            }
          } else {
            // No new messages, slow down polling to reduce server load
            pollingInterval = Math.min(3000, pollingInterval + 200); // Max 3 seconds
          }
        } else {
          console.error(`⚠️ Polling failed: ${response.status}`);
        }
      } catch (error) {
        console.error("💥 Polling error:", error);
        // On error, slow down polling to avoid overwhelming the server
        pollingInterval = Math.min(5000, pollingInterval * 1.5);
      }

      // Continue polling with adaptive interval
      setTimeout(pollInterviewerMessages, pollingInterval);
    };

    // Start polling
    pollInterviewerMessages();

    // Return cleanup function
    return () => {
      isActive = false;
      console.log("🛑 Polling stopped");
      setDebugInfo(prev => ({...prev, pollingActive: false}));
    };
  };

  const handleWebSocketMessage = (data) => {
    console.log("📬 Received message:", data); // Debug logging

    switch (data.type) {
      case "session_update":
        console.log("🔄 Session update received:", data.data);
        setSession((prev) => ({ ...prev, ...data.data }));
        setInterviewStatus(data.data.status || "waiting");
        break;

      case "question":
        console.log("❓ Question received:", data.data);
        setQuestions((prev) => [...prev, data.data]);
        showAlert(
          `💬 New question asked: ${data.data.question.substring(0, 50)}...`,
          "info"
        );
        break;

      case "content_update":
        console.log("📄 Content update received:", data.data);
        setCurrentContent(data.data);
        showAlert(`📝 Content detected: ${data.data.content_type}`, "success");
        break;

      case "transcription":
        console.log("🎤 Transcription received:", data.data);
        setTranscription(data.data.text);
        if (data.data.text.trim()) {
          showAlert(`🗣️ "Transcription: ${data.data.text.substring(0, 30)}..."`, "info");
        }
        break;

      case "evaluation_complete":
        console.log("📊 Evaluation complete:", data.data);
        setEvaluation(data.data);
        showAlert("✅ Evaluation completed", "success");
        break;

      case "connected":
        console.log("🔌 Connection established:", data);
        // Only show alert once, not on every poll
        if (!debugInfo.connectionStatus || debugInfo.connectionStatus !== "connected") {
          showAlert("🎉 Connected to interviewer interface", "success");
        }
        break;

      default:
        console.log("❓ Unknown message type:", data.type);
    }
  };

  const showAlert = (message, severity = "info") => {
    console.log(`🔔 Showing alert: ${message}`);
    setAlert({ open: true, message, severity });
  };

  const handleStartInterview = async () => {
    try {
      console.log("🎬 Starting interview...");

      if (!session || !session.id) {
        console.error("❌ No active session found");
        showAlert("🚫 No active session found", "error");
        return;
      }

      console.log(`🔗 Starting interview for session: ${session.id}`);
      const response = await fetch(`/api/sessions/${session.id}/start`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      });

      if (response.ok) {
        console.log("✅ Interview started successfully");
        showAlert("🎬 Interview started successfully", "success");
        // Status will be updated via WebSocket when backend confirms
      } else {
        // Read response as text first to avoid "body already read" error
        const errorText = await response.text();
        let errorMessage = 'Unknown error';
        
        try {
          const errorData = JSON.parse(errorText);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch (e) {
          // If not JSON, use the text as error message
          errorMessage = errorText || `Server error: ${response.status}`;
        }
        
        console.error(`❌ Start interview failed: ${response.status} - ${errorMessage}`);
        showAlert(`🚫 Failed to start interview: ${errorMessage}`, "error");
      }
    } catch (error) {
      console.error("💥 Start interview error:", error);
      showAlert(`🚫 Failed to start interview: ${error.message}`, "error");
    }
  };

  const handleStopInterview = async () => {
    try {
      console.log("🛑 Stopping interview...");
      const currentSessionId = session?.id || sessionId;
      if (!currentSessionId) {
        showAlert("No active session found", "error");
        return;
      }
      await fetch(`/api/sessions/${currentSessionId}/stop`, { method: "POST" });
      showAlert("⏹️ Interview stopped", "success");
    } catch (error) {
      console.error("💥 Stop interview error:", error);
      showAlert("🚫 Failed to stop interview", "error");
    }
  };

  const sendWebSocketMessage = async (type, data) => {
    try {
      console.log(`📤 Sending message: ${type}`);
      const currentSessionId = session?.id || sessionId;
      if (!currentSessionId) {
        console.error("No session ID available for sending message");
        return;
      }
      const response = await fetch(
        `/api/sessions/${currentSessionId}/messages/interviewer`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ type, ...data }),
        }
      );

      if (!response.ok) {
        console.error("❌ Failed to send message:", await response.text());
      } else {
        console.log("✅ Message sent successfully");
      }
    } catch (error) {
      console.error("💥 Error sending message:", error);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case "waiting":
        return "warning";
      case "presenting":
        return "info";
      case "questioning":
        return "primary";
      case "answering":
        return "secondary";
      case "evaluating":
        return "info";
      case "completed":
        return "success";
      default:
        return "default";
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case "waiting":
        return "⏳";
      case "presenting":
        return "📊";
      case "questioning":
        return "❓";
      case "answering":
        return "🎤";
      case "evaluating":
        return "📈";
      case "completed":
        return "✅";
      default:
        return "❓";
    }
  };

  if (!session) {
    return (
      <Box
        display="flex"
        justifyContent="center"
        alignItems="center"
        minHeight="400px"
      >
        <Typography>Loading session...</Typography>
      </Box>
    );
  }

  return (
    <div>
      {/* Header */}
      <Box mb={3}>
        <Typography variant="h4" component="h1" gutterBottom>
          Interview Session
        </Typography>
        <Box display="flex" alignItems="center" gap={2} mb={2}>
          <Typography variant="h6">
            {session.studentName} - {session.projectTitle}
          </Typography>
          <Chip
            label={`${getStatusIcon(interviewStatus)} ${
              interviewStatus.charAt(0).toUpperCase() + interviewStatus.slice(1)
            }`}
            color={getStatusColor(interviewStatus)}
          />
        </Box>

        {/* Control Buttons */}
        <Box display="flex" gap={2}>
          {interviewStatus === "waiting" && (
            <Button
              variant="contained"
              startIcon={<PlayArrow />}
              onClick={handleStartInterview}
              size="large"
            >
              START INTERVIEW
            </Button>
          )}

          {["presenting", "questioning", "answering"].includes(
            interviewStatus
          ) && (
            <Button
              variant="outlined"
              startIcon={<Stop />}
              onClick={handleStopInterview}
              color="error"
            >
              Stop Interview
            </Button>
          )}
        </Box>
      </Box>

      {/* Progress Bar */}
      <Box mb={3}>
        <LinearProgress
          variant="determinate"
          value={interviewStatus === "completed" ? 100 : 30}
          sx={{ height: 8, borderRadius: 4 }}
        />
      </Box>

      {/* Debug Info Panel */}
      <Box mb={2} p={2} sx={{ backgroundColor: '#f0f0f0', borderRadius: 1 }}>
        <Typography variant="subtitle2" gutterBottom>
          🐞 Debug Information
        </Typography>
        <Box display="flex" gap={2} flexWrap="wrap">
          <Chip label={`Connection: ${debugInfo.connectionStatus}`} size="small" />
          <Chip label={`Polling: ${debugInfo.pollingActive ? 'Active' : 'Inactive'}`} size="small" />
          <Chip label={`Messages: ${debugInfo.messageCount}`} size="small" />
          <Chip label={`Last Update: ${debugInfo.lastMessageTime || 'Never'}`} size="small" />
        </Box>
      </Box>

      {/* Main Content */}
      <Grid container spacing={3}>
        {/* Left Panel - Content & Transcription */}
        <Grid item xs={12} lg={8}>
          <Paper sx={{ p: 3, height: "600px", overflow: "auto" }}>
            <Tabs
              value={currentTab}
              onChange={(e, newValue) => setCurrentTab(newValue)}
            >
              <Tab label="CONTENT MONITOR" />
              <Tab label="TRANSCRIPTION" />
              <Tab label="QUESTIONS" />
              <Tab label="EVALUATION" />
            </Tabs>

            <Box mt={2}>
              {currentTab === 0 && <ContentMonitor content={currentContent} />}
              {currentTab === 1 && (
                <TranscriptionPanel transcription={transcription} />
              )}
              {currentTab === 2 && <QuestionPanel questions={questions} />}
              {currentTab === 3 && <EvaluationPanel evaluation={evaluation} />}
            </Box>
          </Paper>
        </Grid>

        {/* Right Panel - Controls & Status */}
        <Grid item xs={12} lg={4}>
          <ControlPanel
            session={session}
            status={interviewStatus}
            onSendMessage={sendWebSocketMessage}
          />
        </Grid>
      </Grid>

      {/* Alert Snackbar */}
      <Snackbar
        open={alert.open}
        autoHideDuration={6000}
        onClose={() => setAlert({ ...alert, open: false })}
      >
        <Alert
          onClose={() => setAlert({ ...alert, open: false })}
          severity={alert.severity}
          sx={{ width: "100%" }}
        >
          {alert.message}
        </Alert>
      </Snackbar>
    </div>
  );
};

export default Interviewer;
