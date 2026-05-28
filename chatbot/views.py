import logging
import requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from orders.models import OrderItem

logger = logging.getLogger(__name__)


def call_openai_recipe_assistant(ingredients, user_message):
    api_key = settings.OPENAI_API_KEY
    if not api_key:
        return None

    prompt = (
        "You are a helpful recipe assistant focused on reducing food waste. "
        f"The user has the following ingredients in their inventory: {ingredients}. "
        "Suggest 3-5 quick, simple recipes or meal ideas using these items. "
        "Return only the recipe suggestions, with no extra explanation or commentary. "
    )
    if user_message:
        prompt += f"The user asked: {user_message}. "

    try:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "You are a helpful recipe suggestion assistant."},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.7,
                "max_tokens": 250,
            },
            timeout=15,
        )
        if response.ok:
            data = response.json()
            text = data.get("choices", [])[0].get("message", {}).get("content")
            return text.strip() if text else None
        logger.warning("OpenAI recipe assistant request failed: %s %s", response.status_code, response.text)
    except Exception as exc:
        logger.exception("OpenAI recipe assistant error: %s", exc)
    return None


def local_recipe_suggestions(inventory_items, user_message):
    if not inventory_items:
        return (
            "Your inventory is empty right now, but you can still make simple dishes "
            "like vegetable stir-fry, omelette, or fruit salad with pantry staples."
        )

    suggestions = []
    item_text = ", ".join(inventory_items[:6])
    lower_items = [item.lower() for item in inventory_items]
    user_lower = (user_message or "").lower()

    keyword_suggestions = {
        "lettuce": [
            "Make a fresh salad with lettuce, tomatoes, and a simple dressing.",
            "Use lettuce leaves as a wrap for a quick veggie sandwich.",
        ],
        "tomato": [
            "Make a quick tomato pasta or tomato soup.",
            "Add tomatoes to scrambled eggs or a vegetable stir-fry.",
        ],
        "onion": [
            "Use onions in a stir-fry, soup, or curry base.",
            "Caramelize onions for sandwiches, tacos, or pasta topping.",
        ],
        "chicken": [
            "Cook a quick chicken stir-fry with vegetables.",
            "Roast or bake chicken with herbs and serve with salad.",
        ],
        "fish": [
            "Pan-fry the fish and serve it with a side salad or rice.",
            "Use fish in a simple fish stew or soup.",
        ],
        "cheese": [
            "Make a cheesy omelette or baked casserole.",
            "Use cheese in sandwiches, pasta, or a warm gratin.",
        ],
        "milk": [
            "Make a quick smoothie, custard, or creamy soup.",
            "Use milk in pancakes, porridge, or a warm latte.",
        ],
        "egg": [
            "Make scrambled eggs, omelette, or egg fried rice.",
            "Use eggs in a vegetable frittata or breakfast bowl.",
        ],
        "bread": [
            "Make toast, sandwiches, or bread pudding.",
            "Use bread for croutons in salads or soups.",
        ],
        "potato": [
            "Make roasted potatoes, mashed potatoes, or potato curry.",
            "Use potatoes in soups, stews, or baked gratins.",
        ],
        "banana": [
            "Make a banana smoothie or banana pancakes.",
            "Use bananas in oatmeal, toast, or quick bread.",
        ],
        "apple": [
            "Make apple slices with cinnamon, oatmeal, or fruit salad.",
            "Bake apples with oats and a drizzle of honey.",
        ],
    }

    requested_keywords = [keyword for keyword in keyword_suggestions if keyword in user_lower]
    if requested_keywords:
        for keyword in requested_keywords:
            suggestions.extend(keyword_suggestions[keyword])

    if not suggestions:
        for keyword, recipes in keyword_suggestions.items():
            if any(keyword in item for item in lower_items):
                suggestions.extend(recipes)

    if not suggestions:
        suggestions = [
            f"Use {item_text} in a stir-fry, soup, or salad to finish them before they expire.",
            "Mix expiring vegetables and proteins into a simple casserole or one-pot meal.",
            "Make a quick omelette or wrap using the ingredients you have on hand.",
        ]

    unique_suggestions = []
    for suggestion in suggestions:
        if suggestion not in unique_suggestions:
            unique_suggestions.append(suggestion)
    unique_suggestions = unique_suggestions[:3]

    result = []
    for index, suggestion in enumerate(unique_suggestions, start=1):
        result.append(f"{index}. {suggestion}")

    return "\n".join(result)


class RecipeChatbotAPIView(APIView):
    def post(self, request):
        message = (request.data.get("message") or "").strip()
        recent_items = OrderItem.objects.filter(order__user=request.user).select_related("product").order_by("-id")[:50]
        inventory_items = [item.product.name for item in recent_items]
        ingredients = ", ".join(sorted(set(inventory_items))[:10]) if inventory_items else "milk, tomato, onion"

        # Prefer OpenAI if API key is configured
        if settings.OPENAI_API_KEY:
            reply = call_openai_recipe_assistant(ingredients, message)
            if reply:
                return Response({"reply": reply})

        if settings.RECIPE_API_URL:
            response = requests.get(settings.RECIPE_API_URL, params={"ingredients": ingredients}, timeout=10)
            if response.ok:
                return Response({"reply": f"Recipe suggestions for {ingredients}", "data": response.json()})

        fallback = local_recipe_suggestions(inventory_items, message)
        return Response({"reply": fallback})
