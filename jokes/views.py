import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

VALID_CATEGORIES = [
    'Programming', 'Misc', 'Dark',
    'Pun', 'Spooky', 'Christmas',
]

TRIVIA_CATEGORY_MAP = {
    'Programming': 18,
    'Misc': 9,
    'Dark': 9,
    'Pun': 9,
    'Spooky': 11,
    'Christmas': 9,
}

class JokeTriviaView(APIView):

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'category',
                openapi.IN_QUERY,
                description="Category: Programming, Misc, Dark, Pun, Spooky, Christmas",
                type=openapi.TYPE_STRING,
                required=True
            )
        ]
    )
    def get(self, request):
        category = request.query_params.get('category')

        # Error 1: missing parameter
        if not category:
            return Response(
                {
                    "error": "category parameter is required",
                    "valid_categories": VALID_CATEGORIES
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        category = category.capitalize()

        # Error 2: invalid category
        if category not in VALID_CATEGORIES:
            return Response(
                {
                    "error": f"'{category}' is not a valid category",
                    "valid_categories": VALID_CATEGORIES
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Call API 1: JokeAPI
        try:
            r1 = requests.get(
                f"https://v2.jokeapi.dev/joke/{category}",
                timeout=10
            )
            r1.raise_for_status()
            joke_data = r1.json()
        except Exception:
            return Response(
                {"error": "Failed to fetch joke data"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        if joke_data.get('error') == True:
            return Response({
                "error": f"No joke found for category '{category}'",
                "message": joke_data.get('message', 'No results returned from JokeAPI')
            },
            status=status.HTTP_404_NOT_FOUND)

        # Call API 2: Open Trivia DB
        trivia_cat = TRIVIA_CATEGORY_MAP[category]
        try:
            r2 = requests.get(
                f"https://opentdb.com/api.php"
                f"?amount=1&category={trivia_cat}&type=multiple",
                timeout=10
            )
            r2.raise_for_status()
            trivia_data = r2.json()

            # 404 — OpenTDB returned no results
            if not trivia_data.get('results'):
                return Response(
                    {
                        "error": f"No trivia question found for category '{category}'",
                        "message": "OpenTDB returned empty results"
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            trivia = trivia_data['results'][0]

        except Exception:
            return Response(
                {"error": "Failed to fetch trivia data"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        # Transform: handle twopart vs single jokes
        if joke_data['type'] == 'twopart':
            setup = joke_data['setup']
            delivery = joke_data['delivery']
        else:
            setup = joke_data['joke']
            delivery = None

        # Combine both APIs into one response
        return Response({
            "category": category,
            "joke_type": joke_data['type'],
            "joke_setup": setup,
            "joke_delivery": delivery,
            "joke_language": joke_data.get('lang', 'en'),
            "joke_is_safe": joke_data.get('safe', False),
            "trivia_question": trivia['question'],
            "trivia_correct_answer": trivia['correct_answer'],
            "trivia_difficulty": trivia['difficulty'],
            "trivia_topic": trivia['category'],
        })