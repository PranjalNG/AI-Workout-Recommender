import React, { useState, useEffect } from 'react';
import Container from '@mui/material/Container';
import Typography from '@mui/material/Typography';
import Grid from '@mui/material/Grid';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import CardActions from '@mui/material/CardActions';
import Button from '@mui/material/Button';
import Tabs from '@mui/material/Tabs';
import Tab from '@mui/material/Tab';
import Box from '@mui/material/Box';
import Alert from '@mui/material/Alert';
import { useNavigate, useSearchParams } from 'react-router-dom';
import CircularProgress from '@mui/material/CircularProgress';
import Fade from '@mui/material/Fade';
import PageContainer from '../theme/PageContainer';
import StyledCard from '../theme/StyledCard';

interface ExerciseCategory {
  [key: string]: string[];
}

const ExerciseList = () => {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [categories, setCategories] = useState<ExerciseCategory>({});
  const [availableExercises, setAvailableExercises] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // Get category from URL or default to first category
  const categoryNames = Object.keys(categories);
  const categoryParam = searchParams.get('category');
  const initialCategoryIndex = categoryParam 
    ? categoryNames.indexOf(categoryParam)
    : 0;
  const [selectedCategory, setSelectedCategory] = useState(initialCategoryIndex);

  const categoryIcons: { [key: string]: string } = {
    'UPPER BODY': '💪',
    'LOWER BODY': '🦵',
    'CORE': '🧘',
    'FULL BODY': '🏋️',
    'BOXING': '🥊',
    // Add more as needed
  };

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        // Try to fetch from backend (use proxy if available, fallback to direct URL)
        const apiBase = process.env.REACT_APP_API_URL || '/api';
        const [categoriesResponse, exercisesResponse] = await Promise.all([
          fetch(`${apiBase}/exercises/categories`, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
          }).catch(() => {
            // Try direct URL if proxy fails
            return fetch('http://localhost:8000/api/exercises/categories').catch(() => null);
          }),
          fetch(`${apiBase}/exercises/available`, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
          }).catch(() => {
            // Try direct URL if proxy fails
            return fetch('http://localhost:8000/api/exercises/available').catch(() => null);
          }),
        ]);

        // If backend is available, use it
        if (categoriesResponse && categoriesResponse.ok && exercisesResponse && exercisesResponse.ok) {
          const categoriesData = await categoriesResponse.json();
          const exercisesData = await exercisesResponse.json();
          setCategories(categoriesData);
          setAvailableExercises(exercisesData);
          
          // Update selected category based on URL after categories are loaded
          const categoryNames = Object.keys(categoriesData);
          const categoryParam = searchParams.get('category');
          const categoryIndex = categoryParam 
            ? categoryNames.indexOf(categoryParam)
            : 0;
          setSelectedCategory(categoryIndex >= 0 ? categoryIndex : 0);
        } else {
          // Fallback to default categories if backend is not available
          console.warn('Backend not available, using default exercise categories');
          const defaultCategories: ExerciseCategory = {
            "Upper Body": [
              "bench", "ohp", "pushup", "dip", "shoulder_press", "lateral_raise",
              "front_raise", "tricep_extension", "tricep_pushdown", "pull_up",
              "chin_up", "row"
            ],
            "Lower Body": [
              "squat", "deadlift", "romanian_deadlift", "leg_press", "calf_raise",
              "lunges", "leg_extension", "leg_curl"
            ],
            "Core": [
              "plank", "sit_up", "russian_twist", "leg_raise", "bicycle_crunch",
              "hanging_knee_raise", "v_up", "side_plank", "toe_touch"
            ],
            "Full Body": [
              "burpee", "mountain_climber", "jumping_jack"
            ]
          };
          setCategories(defaultCategories);
          setAvailableExercises([]); // All exercises available in fallback mode
          
          const categoryNames = Object.keys(defaultCategories);
          const categoryParam = searchParams.get('category');
          const categoryIndex = categoryParam 
            ? categoryNames.indexOf(categoryParam)
            : 0;
          setSelectedCategory(categoryIndex >= 0 ? categoryIndex : 0);
        }
      } catch (error) {
        console.error('Error fetching data:', error);
        console.warn('Backend not available. Using fallback exercise categories.');
        // Use fallback categories even on error
        const defaultCategories: ExerciseCategory = {
          "Upper Body": [
            "bench", "ohp", "pushup", "dip", "shoulder_press", "lateral_raise",
            "front_raise", "tricep_extension", "tricep_pushdown", "pull_up",
            "chin_up", "row"
          ],
          "Lower Body": [
            "squat", "deadlift", "romanian_deadlift", "leg_press", "calf_raise",
            "lunges", "leg_extension", "leg_curl"
          ],
          "Core": [
            "plank", "sit_up", "russian_twist", "leg_raise", "bicycle_crunch",
            "hanging_knee_raise", "v_up", "side_plank", "toe_touch"
          ],
          "Full Body": [
            "burpee", "mountain_climber", "jumping_jack"
          ]
        };
        setCategories(defaultCategories);
        setAvailableExercises([]);
        // Don't show error if we have fallback data
        // setError('Backend not available. Showing default exercises.');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [searchParams]);

  const handleCategoryChange = (event: React.SyntheticEvent, newValue: number) => {
    setSelectedCategory(newValue);
    const categoryNames = Object.keys(categories);
    setSearchParams({ category: categoryNames[newValue] });
  };

  const currentCategory = categoryNames[selectedCategory];
  const exercises = categories[currentCategory] || [];

  if (loading) {
    return (
      <PageContainer>
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
          <CircularProgress />
        </Box>
      </PageContainer>
    );
  }

  if (error) {
    return (
      <PageContainer>
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      </PageContainer>
    );
  }

  if (!categories || Object.keys(categories).length === 0) {
    return (
      <PageContainer>
        <Alert severity="info">
          No exercise categories available.
        </Alert>
      </PageContainer>
    );
  }

  if (exercises.length === 0) {
    return (
      <PageContainer>
        <Card
          sx={{
            mb: 4,
            borderRadius: 5,
            boxShadow: 8,
            background: 'rgba(255,255,255,0.45)',
            backdropFilter: 'blur(8px)',
            p: { xs: 2, sm: 4 },
            pt: 3,
          }}
        >
          <Typography variant="h4" component="h1" gutterBottom>
            Exercise Library
          </Typography>
          <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
            <Tabs
              value={selectedCategory}
              onChange={handleCategoryChange}
              variant="scrollable"
              scrollButtons="auto"
            >
              {categoryNames.map((category, index) => (
                <Tab key={category} label={category} />
              ))}
            </Tabs>
          </Box>
        </Card>
        <Alert severity="info">
          No exercises found in this category.
        </Alert>
      </PageContainer>
    );
  }

  return (
    <PageContainer>
      <Card
        sx={{
          mb: 4,
          borderRadius: 5,
          boxShadow: 8,
          background: 'rgba(255,255,255,0.45)',
          backdropFilter: 'blur(8px)',
          p: { xs: 2, sm: 4 },
          pt: 3,
        }}
      >
        <Typography variant="h4" component="h1" gutterBottom>
          Exercise Library
        </Typography>

        <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
          <Tabs
            value={selectedCategory}
            onChange={handleCategoryChange}
            variant="scrollable"
            scrollButtons="auto"
          >
            {categoryNames.map((category, index) => (
              <Tab key={category} label={category} />
            ))}
          </Tabs>
        </Box>
      </Card>

      <Grid container spacing={3}>
        {exercises.map((exercise) => {
          const isAvailable = availableExercises.includes(exercise);
          const icon = categoryIcons[currentCategory?.toUpperCase()] || '🏃';
          return (
            <Grid item xs={12} sm={6} md={4} key={exercise}>
              <StyledCard
                title={exercise.split('_').map(word =>
                  word.charAt(0).toUpperCase() + word.slice(1)
                ).join(' ')}
                subtitle={currentCategory}
                icon={icon}
                actionText="VIEW DETAILS"
                onAction={() => navigate(`/exercises/${exercise}?category=${currentCategory}`)}
              />
            </Grid>
          );
        })}
      </Grid>
    </PageContainer>
  );
};

export default ExerciseList; 