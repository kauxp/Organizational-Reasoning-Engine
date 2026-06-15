import axios from 'axios';

const api = axios.create({ baseURL: '/api' });

export const submitQuestion = (text) =>
  api.post('/questions', { text }).then((r) => r.data);

export const listQuestions = () =>
  api.get('/questions').then((r) => r.data);

export const getQuestion = (id) =>
  api.get(`/questions/${id}`).then((r) => r.data);

export const submitExpertAnswer = (id, text) =>
  api.post(`/questions/${id}/expert-answer`, { text }).then((r) => r.data);

export const getAnalyticsSummary = () =>
  api.get('/analytics/summary').then((r) => r.data);

export const getLearningEvents = () =>
  api.get('/analytics/events').then((r) => r.data);

export default api;
