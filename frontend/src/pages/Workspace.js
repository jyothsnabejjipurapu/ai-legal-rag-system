import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Tabs,
  Tab,
  Paper,
  List,
  ListItem,
  ListItemText,
  CircularProgress,
  Chip,
} from '@mui/material';
import axios from 'axios';

const Workspace = () => {
  const [tabValue, setTabValue] = useState(0);
  const [drafts, setDrafts] = useState([]);
  const [queries, setQueries] = useState([]);
  const [bookmarks, setBookmarks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [draftsRes, queriesRes, bookmarksRes] = await Promise.all([
        axios.get('/api/my/workspace/my_drafts/'),
        axios.get('/api/my/workspace/my_queries/'),
        axios.get('/api/my/workspace/my_bookmarks/'),
      ]);
      setDrafts(draftsRes.data);
      setQueries(queriesRes.data);
      setBookmarks(bookmarksRes.data);
    } catch (error) {
      console.error('Failed to fetch workspace data:', error);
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

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        My Workspace
      </Typography>
      <Paper sx={{ mt: 2 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
          <Tab label="Drafts" />
          <Tab label="Query History" />
          <Tab label="Bookmarks" />
        </Tabs>
        {tabValue === 0 && (
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              My Drafts ({drafts.length})
            </Typography>
            <List>
              {drafts.length > 0 ? (
                drafts.map((draft) => (
                  <ListItem key={draft.id} divider>
                    <ListItemText
                      primary={draft.title}
                      secondary={
                        <>
                          <Chip
                            label={draft.draft_type}
                            size="small"
                            sx={{ mr: 1 }}
                          />
                          {new Date(draft.created_at).toLocaleString()}
                        </>
                      }
                    />
                  </ListItem>
                ))
              ) : (
                <ListItem>
                  <ListItemText primary="No drafts yet" />
                </ListItem>
              )}
            </List>
          </Box>
        )}
        {tabValue === 1 && (
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Query History ({queries.length})
            </Typography>
            <List>
              {queries.length > 0 ? (
                queries.map((query) => (
                  <ListItem key={query.id} divider>
                    <ListItemText
                      primary={query.query_text}
                      secondary={
                        <>
                          {new Date(query.created_at).toLocaleString()}
                          {query.citations && query.citations.length > 0 && (
                            <Chip
                              label={`${query.citations.length} citations`}
                              size="small"
                              sx={{ ml: 1 }}
                            />
                          )}
                        </>
                      }
                    />
                  </ListItem>
                ))
              ) : (
                <ListItem>
                  <ListItemText primary="No queries yet" />
                </ListItem>
              )}
            </List>
          </Box>
        )}
        {tabValue === 2 && (
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Bookmarks ({bookmarks.length})
            </Typography>
            <List>
              {bookmarks.length > 0 ? (
                bookmarks.map((bookmark) => (
                  <ListItem key={bookmark.id} divider>
                    <ListItemText
                      primary={bookmark.document_data?.title || 'Document'}
                      secondary={
                        <>
                          {new Date(bookmark.created_at).toLocaleString()}
                          {bookmark.note_text && ` • ${bookmark.note_text}`}
                        </>
                      }
                    />
                  </ListItem>
                ))
              ) : (
                <ListItem>
                  <ListItemText primary="No bookmarks yet" />
                </ListItem>
              )}
            </List>
          </Box>
        )}
      </Paper>
    </Box>
  );
};

export default Workspace;

