import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Paper,
  Grid,
  Card,
  CardContent,
  CircularProgress,
  Button,
  Alert,
} from '@mui/material';
import axios from 'axios';

const AdminPanel = () => {
  const [stats, setStats] = useState(null);
  const [vectorStats, setVectorStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [reindexing, setReindexing] = useState(false);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const [statsRes, vectorRes] = await Promise.all([
        axios.get('/api/admin/stats/'),
        axios.get('/api/admin/vector-stats/'),
      ]);
      setStats(statsRes.data);
      setVectorStats(vectorRes.data);
    } catch (error) {
      setError('Failed to fetch admin statistics');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleReindex = async () => {
    if (!window.confirm('Are you sure you want to reindex all documents? This may take a while.')) {
      return;
    }

    setReindexing(true);
    try {
      await axios.post('/api/admin/reindex/', {});
      alert('Reindexing started. Check back later.');
    } catch (error) {
      alert('Failed to start reindexing');
    } finally {
      setReindexing(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Admin Panel
      </Typography>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              System Statistics
            </Typography>
            {stats && (
              <Box>
                <Typography variant="body1">
                  Total Documents: {stats.total_documents}
                </Typography>
                <Typography variant="body1">
                  Total Chunks: {stats.total_chunks}
                </Typography>
                <Typography variant="body1">
                  Total Queries: {stats.total_queries}
                </Typography>
                <Typography variant="body1">
                  Total Bookmarks: {stats.total_bookmarks}
                </Typography>
                <Typography variant="body1">
                  Processed Documents: {stats.processed_documents}
                </Typography>
              </Box>
            )}
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Vector Database Statistics
            </Typography>
            {vectorStats && (
              <Box>
                <Typography variant="body1">
                  Collection: {vectorStats.collection_name}
                </Typography>
                <Typography variant="body1">
                  Points Count: {vectorStats.points_count}
                </Typography>
                <Typography variant="body1">
                  Vectors Count: {vectorStats.vectors_count}
                </Typography>
                <Typography variant="body1">
                  Indexed Vectors: {vectorStats.indexed_vectors_count}
                </Typography>
              </Box>
            )}
          </Paper>
        </Grid>
        <Grid item xs={12}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Actions
            </Typography>
            <Button
              variant="contained"
              onClick={handleReindex}
              disabled={reindexing}
            >
              {reindexing ? 'Reindexing...' : 'Reindex All Documents'}
            </Button>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default AdminPanel;

