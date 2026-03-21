# Automated tests for JokeTriviaView using mocking
from django.test import TestCase
from unittest.mock import patch

class JokeTriviaTestCase(TestCase):

    @patch('jokes.views.requests.get')
    def test_valid_category(self, mock_get):
        mock_joke = type('R', (), {
            'json': lambda self: {
                'error': False,
                'type': 'twopart',
                'setup': 'Why do Java devs wear glasses?',
                'delivery': 'Because they do not C#!',
                'lang': 'en',
                'safe': True,
                'category': 'Programming'
            },
            'raise_for_status': lambda self: None
        })()
        mock_trivia = type('R', (), {
            'json': lambda self: {
                'results': [{
                    'question': 'What does CPU stand for?',
                    'correct_answer': 'Central Processing Unit',
                    'difficulty': 'easy',
                    'category': 'Science: Computers'
                }]
            },
            'raise_for_status': lambda self: None
        })()
        mock_get.side_effect = [mock_joke, mock_trivia]
        response = self.client.get(
            '/api/v1/joke-trivia-summary/?category=Programming'
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['category'], 'Programming')

    def test_missing_category(self):
        response = self.client.get('/api/v1/joke-trivia-summary/')
        self.assertEqual(response.status_code, 400)

    def test_invalid_category(self):
        response = self.client.get(
            '/api/v1/joke-trivia-summary/?category=Sports'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('valid_categories', response.data)

    @patch('jokes.views.requests.get')
    def test_joke_not_found(self, mock_get):
        mock_joke = type('R', (), {
            'json': lambda self: {
                'error': True,
                'message': 'No matching joke found'
            },
            'raise_for_status': lambda self: None
        })()
        mock_get.side_effect = [mock_joke]
        response = self.client.get(
            '/api/v1/joke-trivia-summary/?category=Programming'
        )
        self.assertEqual(response.status_code, 404)
        self.assertIn('error', response.data)

    @patch('jokes.views.requests.get')
    def test_trivia_not_found(self, mock_get):
        mock_joke = type('R', (), {
            'json': lambda self: {
                'error': False,
                'type': 'twopart',
                'setup': 'Why do Java devs wear glasses?',
                'delivery': 'Because they do not C#!',
                'lang': 'en',
                'safe': True,
                'category': 'Programming'
            },
            'raise_for_status': lambda self: None
        })()
        mock_trivia = type('R', (), {
            'json': lambda self: {
                'results': []
            },
            'raise_for_status': lambda self: None
        })()
        mock_get.side_effect = [mock_joke, mock_trivia]
        response = self.client.get(
            '/api/v1/joke-trivia-summary/?category=Programming'
        )
        self.assertEqual(response.status_code, 404)
        self.assertIn('error', response.data)