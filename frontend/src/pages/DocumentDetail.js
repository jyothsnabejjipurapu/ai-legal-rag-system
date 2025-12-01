import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Paper,
  Button,
  CircularProgress,
  Tabs,
  Tab,
  Chip,
  List,
  ListItem,
  ListItemText,
} from '@mui/material';
import axios from 'axios';
import { ArrowBack as BackIcon } from '@mui/icons-material';

const DocumentDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [document, setDocument] = useState(null);
  const [chunks, setChunks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [tabValue, setTabValue] = useState(0);

  useEffect(() => {
    fetchDocument();
    fetchChunks();
  }, [id]);

  const fetchDocument = async () => {
    try {
      const response = await axios.get(`/api/documents/${id}/`);
      setDocument(response.data);
    } catch (error) {
      console.error('Failed to fetch document:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchChunks = async () => {
    try {
      const response = await axios.get(`/api/documents/${id}/chunks/`);
      setChunks(response.data);
    } catch (error) {
      console.error('Failed to fetch chunks:', error);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (!document) {
    return (
      <Box>
        <Typography variant="h6" color="error">
          Document not found
        </Typography>
      </Box>
    );
  }

  return (
    <Box>
      <Button
        startIcon={<BackIcon />}
        onClick={() => navigate('/documents')}
        sx={{ mb: 2 }}
      >
        Back to Documents
      </Button>
      <Typography variant="h4" gutterBottom>
        {document.title}
      </Typography>
      <Box sx={{ mb: 2 }}>
        <Chip
          label={document.is_processed ? 'Processed' : 'Processing'}
          color={document.is_processed ? 'success' : 'warning'}
          sx={{ mr: 1 }}
        />
        <Chip label={`${document.page_count} pages`} />
        <Chip label={`${document.chunks_count || 0} chunks`} />
      </Box>
      <Paper sx={{ p: 2 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
          <Tab label="Overview" />
          <Tab label="Text" />
          <Tab label="Chunks" />
        </Tabs>
        {tabValue === 0 && (
          <Box sx={{ mt: 2 }}>
            <Typography variant="h6" gutterBottom>
              Document Information
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Uploaded: {new Date(document.uploaded_at).toLocaleString()}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              File Size: {(document.file_size / 1024 / 1024).toFixed(2)} MB
            </Typography>
            {document.original_pdf_url && (
              <Button
                variant="outlined"
                href={document.original_pdf_url}
                target="_blank"
                sx={{ mt: 2 }}
              >
                View PDF
              </Button>
            )}
          </Box>
        )}
        {tabValue === 1 && (
          <Box sx={{ mt: 2 }}>
            <Typography variant="h6" gutterBottom>
              Extracted Text
            </Typography>
            <Paper sx={{ p: 2, maxHeight: '600px', overflow: 'auto', bgcolor: 'grey.50' }}>
              <Typography variant="body2" component="pre" sx={{ whiteSpace: 'pre-wrap' }}>
                {document.extracted_text || 'No text extracted'}
              </Typography>
            </Paper>
          </Box>
        )}
        {tabValue === 2 && (
          <Box sx={{ mt: 2 }}>
            <Typography variant="h6" gutterBottom>
              Document Chunks ({chunks.length})
            </Typography>
            <List>
              {chunks.map((chunk, index) => (
                <ListItem key={chunk.id} divider>
                  <ListItemText
                    primary={`Chunk ${chunk.chunk_index + 1}`}
                    secondary={
                      <Typography
                        variant="body2"
                        sx={{
                          maxHeight: '100px',
                          overflow: 'auto',
                          mt: 1,
                        }}
                      >
                        {chunk.chunk_text.substring(0, 500)}
                        {chunk.chunk_text.length > 500 ? '...' : ''}
                      </Typography>
                    }
                  />
                </ListItem>
              ))}
            </List>
          </Box>
        )}
      </Paper>
    </Box>
  );
};

export default DocumentDetail;

