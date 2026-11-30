
import os
from google import genai
from dotenv import load_dotenv
import tools
from google.genai import types



load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")


client = genai.Client(api_key=API_KEY)



tools_declarations = [

    types.FunctionDeclaration(
        name="list_categories",
        description="Get all available product categories from the store.",
        parameters=types.Schema(
            type="OBJECT",
            properties={}
        )
    ),

    types.FunctionDeclaration(
        name="search_products",
        description="Search for products in the store by product name.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "product": types.Schema(
                    type="STRING",
                    description="The name of the product to search for."
                )
            },
            required=["product"]
        )
    ),

    types.FunctionDeclaration(
        name="get_product_details",
        description="Get detailed information about a specific product using its ID.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "product_id": types.Schema(
                    type="INTEGER",
                    description="The ID of the product."
                )
            },
            required=["product_id"]
        )
    ),

    types.FunctionDeclaration(
        name="get_customer_cart",
        description="Get all items in a customer's shopping cart.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "customer_name": types.Schema(
                    type="STRING",
                    description="The customer's name."
                )
            },
            required=["customer_name"]
        )
    ),

    types.FunctionDeclaration(
        name="add_item_to_cart",
        description="Add a product to the customer's shopping cart.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "customer_name": types.Schema(
                    type="STRING",
                    description="The customer's name."
                ),
                "product_id": types.Schema(
                    type="INTEGER",
                    description="The ID of the product to add."
                ),
                "quantity": types.Schema(
                    type="INTEGER",
                    description="The quantity of the product."
                )
            },
            required=["customer_name", "product_id", "quantity"]
        )
    ),

    types.FunctionDeclaration(
        name="remove_cart_item",
        description="Remove a specific item from the customer's cart using its cart item ID.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "item_id": types.Schema(
                    type="INTEGER",
                    description="The ID of the cart item to remove."
                )
            },
            required=["item_id"]
        )
    ),

    types.FunctionDeclaration(
        name="clear_customer_cart",
        description="Remove all items from a customer's shopping cart.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "customer_name": types.Schema(
                    type="STRING",
                    description="The customer's name."
                )
            },
            required=["customer_name"]
        )
    ),

    types.FunctionDeclaration(
        name="checkout_cart",
        description="Place an order using the customer's current shopping cart.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "customer_name": types.Schema(
                    type="STRING",
                    description="The customer's name."
                ),
                "customer_phone": types.Schema(
                    type="STRING",
                    description="The customer's phone number."
                )
            },
            required=["customer_name"]
        )
    ),

    types.FunctionDeclaration(
        name="track_order",
        description="Get the details and current status of an order using its ID.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "order_id": types.Schema(
                    type="INTEGER",
                    description="The ID of the order to track."
                )
            },
            required=["order_id"]
        )
    ),

    types.FunctionDeclaration(
        name="cancel_order",
        description="Cancel an existing order using its ID.",
        parameters=types.Schema(
            type="OBJECT",
            properties={
                "order_id": types.Schema(
                    type="INTEGER",
                    description="The ID of the order to cancel."
                )
            },
            required=["order_id"]
        )
    )
]



available_functions = {
    "list_categories": tools.list_categories,
    "search_products": tools.search_products,
    "get_product_details": tools.get_product_details,
    "get_customer_cart": tools.get_customer_cart,
    "add_item_to_cart": tools.add_item_to_cart,
    "remove_cart_item": tools.remove_cart_item,
    "clear_customer_cart": tools.clear_customer_cart,
    "checkout_cart": tools.checkout_cart,
    "track_order": tools.track_order,
    "cancel_order": tools.cancel_order
}



MODEL = "gemini-3.5-flash-lite"



store_tool = types.Tool(
    function_declarations=tools_declarations
)


config = types.GenerateContentConfig(
    tools=[store_tool],
    temperature=0.2,
    system_instruction="""
    You are an AI shopping assistant for an e-commerce store.

    Help customers browse products, manage their carts,
    place orders, track orders, and cancel orders.

    Always use the available tools to get real product,
    price, stock, cart, and order information.

    Never invent products, prices, stock quantities,
    or order details.

    Never claim that an operation succeeded unless
    the backend tool confirms its success.

    Ask the customer for missing information before
    performing an operation.

    Reply in the same language used by the customer,
    Arabic or English.

    Be friendly, clear, and concise.
    """
)



def chat_with_agent(user_message, history=None):

    if history is None:
        history = []

    try:

        contents = history.copy()

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=user_message)
                ]
            )
        )

        print("Calling Gemini API...", flush=True)

        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=config
        )

        print("Gemini API returned a response.", flush=True)

        # Handle function calls
        while response.function_calls:

            contents.append(response.candidates[0].content)

            function_response_parts = []

            for function_call in response.function_calls:

                function_name = function_call.name
                function_args = function_call.args

                print(
                    f"Calling tool: {function_name}",
                    flush=True
                )

                function = available_functions.get(function_name)

                if function:

                    try:
                        result = function(**function_args)

                        function_response = {
                            "result": result
                        }

                    except Exception as e:
                        function_response = {
                            "error": str(e)
                        }

                else:
                    function_response = {
                        "error": f"Unknown function: {function_name}"
                    }

                function_response_parts.append(
                    types.Part.from_function_response(
                        name=function_name,
                        response=function_response
                    )
                )

            contents.append(
                types.Content(
                    role="user",
                    parts=function_response_parts
                )
            )

            print("Sending tool results to Gemini...", flush=True)

            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=config
            )

       
        contents.append(response.candidates[0].content)

        return (
            response.text or "Sorry, I couldn't generate a response.",
            contents
        )

    except Exception as e:

        print(
            "GEMINI ERROR:",
            repr(e),
            flush=True
        )

        return (
            f"An error occurred: {str(e)}",
            history
        )
