import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  TextField,
  Button,
  Paper,
  MenuItem,
  Select,
  FormControl,
  InputLabel,
  CircularProgress,
  Alert,
  Card,
  CardContent,
  Grid,
} from '@mui/material';
import axios from 'axios';

const Drafting = () => {
  const [draftType, setDraftType] = useState('NOTICE');
  const [context, setContext] = useState('');
  const [tone, setTone] = useState('FORMAL');
  const [language, setLanguage] = useState('English');
  const [title, setTitle] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [documents, setDocuments] = useState([]);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    try {
      const response = await axios.get('/api/documents/');
      setDocuments(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch documents:', error);
    }
  };

  const handleGenerate = async () => {
    if (!context.trim()) {
      setError('Please provide context for the draft');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await axios.post('/api/draft/', {
        draft_type: draftType,
        context: context,
        tone: tone,
        language: language,
        title: title || undefined,
      });
      setResult(response.data);
    } catch (error) {
      setError(error.response?.data?.error || 'Failed to generate draft');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Legal Drafting Assistant
      </Typography>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Draft Configuration
            </Typography>
            <FormControl fullWidth sx={{ mb: 2 }}>
              <InputLabel>Draft Type</InputLabel>
              <Select
                value={draftType}
                onChange={(e) => setDraftType(e.target.value)}
                label="Draft Type"
              >
                <MenuItem value="NOTICE">Legal Notice</MenuItem>
                <MenuItem value="PETITION">Petition</MenuItem>
                <MenuItem value="AFFIDAVIT">Affidavit</MenuItem>
                <MenuItem value="RTI">RTI Request</MenuItem>
                <MenuItem value="REPLY">Reply</MenuItem>
                <MenuItem value="COUNTER_AFFIDAVIT">Counter Affidavit</MenuItem>
                <MenuItem value="CONTRACT">Contract</MenuItem>
                <MenuItem value="OPINION">Legal Opinion</MenuItem>
                <MenuItem value="SUMMARY">Case Summary</MenuItem>
              </Select>
            </FormControl>
            <TextField
              fullWidth
              label="Title (optional)"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              sx={{ mb: 2 }}
            />
            <TextField
              fullWidth
              label="Context / Situation"
              multiline
              rows={6}
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder="Describe the situation, facts, and requirements for the draft..."
              sx={{ mb: 2 }}
              required
            />
            <FormControl fullWidth sx={{ mb: 2 }}>
              <InputLabel>Tone</InputLabel>
              <Select value={tone} onChange={(e) => setTone(e.target.value)} label="Tone">
                <MenuItem value="POLITE">Polite</MenuItem>
                <MenuItem value="ASSERTIVE">Assertive</MenuItem>
                <MenuItem value="STRICT">Strict</MenuItem>
                <MenuItem value="FORMAL">Formal</MenuItem>
              </Select>
            </FormControl>
            <TextField
              fullWidth
              label="Language"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              sx={{ mb: 2 }}
            />
            <Button
              variant="contained"
              fullWidth
              onClick={handleGenerate}
              disabled={loading || !context.trim()}
            >
              {loading ? 'Generating...' : 'Generate Draft'}
            </Button>
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          {loading && (
            <Box display="flex" justifyContent="center" p={4}>
              <CircularProgress />
            </Box>
          )}
          {result && (
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  {result.title}
                </Typography>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Type: {result.draft_type} • Tone: {result.tone}
                </Typography>
                <Paper
                  sx={{
                    p: 2,
                    mt: 2,
                    bgcolor: 'grey.50',
                    maxHeight: '600px',
                    overflow: 'auto',
                  }}
                >
                  <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                    {result.content}
                  </Typography>
                </Paper>
                {result.citations && result.citations.length > 0 && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="subtitle2" gutterBottom>
                      Citations:
                    </Typography>
                    {result.citations.map((citation, index) => (
                      <Typography key={index} variant="caption" display="block">
                        {citation}
                      </Typography>
                    ))}
                  </Box>
                )}
              </CardContent>
            </Card>
          )}
        </Grid>
      </Grid>
    </Box>
  );
};

export default Drafting;

