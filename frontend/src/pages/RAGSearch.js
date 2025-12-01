import React, { useState } from 'react';
import {
  Box,
  Typography,
  TextField,
  Button,
  Paper,
  CircularProgress,
  Card,
  CardContent,
  Chip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Alert,
} from '@mui/material';
import { Search as SearchIcon, ExpandMore as ExpandMoreIcon } from '@mui/icons-material';
import axios from 'axios';

const RAGSearch = () => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSearch = async () => {
    if (!query.trim()) {
      setError('Please enter a search query');
      return;
    }

    setLoading(true);
    setError('');
    setResults(null);

    try {
      const response = await axios.post('/api/rag/query/', {
        query: query,
        top_k: 5,
      });
      setResults(response.data);
    } catch (error) {
      setError(error.response?.data?.error || 'Search failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        RAG Search
      </Typography>
      <Paper sx={{ p: 3, mb: 3 }}>
        <TextField
          fullWidth
          label="Enter your legal question"
          multiline
          rows={3}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="e.g., What is the ratio decidendi in XYZ vs State case?"
          sx={{ mb: 2 }}
        />
        <Button
          variant="contained"
          startIcon={<SearchIcon />}
          onClick={handleSearch}
          disabled={loading}
          fullWidth
        >
          {loading ? 'Searching...' : 'Search'}
        </Button>
      </Paper>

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

      {results && (
        <Box>
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Answer
              </Typography>
              <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                {results.answer}
              </Typography>
            </CardContent>
          </Card>

          {results.citations && results.citations.length > 0 && (
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" gutterBottom>
                Citations ({results.citations.length})
              </Typography>
              {results.citations.map((citation, index) => (
                <Chip
                  key={index}
                  label={`Document ${citation.document_id}, Chunk ${citation.chunk_index}`}
                  sx={{ mr: 1, mb: 1 }}
                  color="primary"
                />
              ))}
            </Box>
          )}

          {results.retrieved_chunks && results.retrieved_chunks.length > 0 && (
            <Box>
              <Typography variant="h6" gutterBottom>
                Retrieved Context ({results.retrieved_chunks.length})
              </Typography>
              {results.retrieved_chunks.map((chunk, index) => (
                <Accordion key={index} sx={{ mb: 1 }}>
                  <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                    <Box>
                      <Typography variant="subtitle1">
                        {chunk.document_title || `Document ${chunk.document_id}`}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Chunk {chunk.chunk_index} • Relevance: {(chunk.score * 100).toFixed(1)}%
                      </Typography>
                    </Box>
                  </AccordionSummary>
                  <AccordionDetails>
                    <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
                      {chunk.full_text || chunk.text}
                    </Typography>
                  </AccordionDetails>
                </Accordion>
              ))}
            </Box>
          )}
        </Box>
      )}
    </Box>
  );
};

export default RAGSearch;

