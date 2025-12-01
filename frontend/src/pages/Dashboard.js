import React, { useState, useEffect } from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  CircularProgress,
  List,
  ListItem,
  ListItemText,
  Button,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import {
  Description as DocumentIcon,
  Edit as DraftIcon,
  Search as SearchIcon,
  Bookmark as BookmarkIcon,
} from '@mui/icons-material';

const Dashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await axios.get('/api/my/workspace/dashboard/');
      setData(response.data);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  const stats = data?.stats || {};

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard
      </Typography>
      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Documents
                  </Typography>
                  <Typography variant="h4">{stats.total_documents || 0}</Typography>
                </Box>
                <DocumentIcon sx={{ fontSize: 40, color: 'primary.main' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Drafts
                  </Typography>
                  <Typography variant="h4">{stats.total_drafts || 0}</Typography>
                </Box>
                <DraftIcon sx={{ fontSize: 40, color: 'secondary.main' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Queries
                  </Typography>
                  <Typography variant="h4">{stats.total_queries || 0}</Typography>
                </Box>
                <SearchIcon sx={{ fontSize: 40, color: 'success.main' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Bookmarks
                  </Typography>
                  <Typography variant="h4">{stats.total_bookmarks || 0}</Typography>
                </Box>
                <BookmarkIcon sx={{ fontSize: 40, color: 'warning.main' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Recent Documents
            </Typography>
            <List>
              {data?.recent_documents?.length > 0 ? (
                data.recent_documents.map((doc) => (
                  <ListItem
                    key={doc.id}
                    button
                    onClick={() => navigate(`/documents/${doc.id}`)}
                  >
                    <ListItemText
                      primary={doc.title}
                      secondary={`${doc.page_count} pages • ${new Date(doc.uploaded_at).toLocaleDateString()}`}
                    />
                  </ListItem>
                ))
              ) : (
                <ListItem>
                  <ListItemText primary="No documents yet" />
                </ListItem>
              )}
            </List>
            <Button
              variant="outlined"
              fullWidth
              onClick={() => navigate('/documents')}
              sx={{ mt: 1 }}
            >
              View All Documents
            </Button>
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Recent Drafts
            </Typography>
            <List>
              {data?.recent_drafts?.length > 0 ? (
                data.recent_drafts.map((draft) => (
                  <ListItem key={draft.id}>
                    <ListItemText
                      primary={draft.title}
                      secondary={`${draft.draft_type} • ${new Date(draft.created_at).toLocaleDateString()}`}
                    />
                  </ListItem>
                ))
              ) : (
                <ListItem>
                  <ListItemText primary="No drafts yet" />
                </ListItem>
              )}
            </List>
            <Button
              variant="outlined"
              fullWidth
              onClick={() => navigate('/drafting')}
              sx={{ mt: 1 }}
            >
              Create New Draft
            </Button>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;

