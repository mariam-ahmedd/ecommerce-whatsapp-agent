import requests 

BASEURL = "http://127.0.0.1:8000" 

def list_categories() : 
    try : 
        response = requests.get(f"{BASEURL}/categories")  
        response.raise_for_status() 
        
        return response.json() 
    except requests.exceptions.RequestException as e : 
        return {"error" : str(e)} 
    
    
def search_products(product) : 
    try : 
        response = requests.get(f"{BASEURL}/products?search={product}") 
        response.raise_for_status() 
        return response.json() 
    except requests.exceptions.RequestException as e : 
        return {"error" : str(e)} 
    
def get_product_details(product_id) : 
    try : 
        response = requests.get(f"{BASEURL}/products/{product_id}")
        response.raise_for_status() 
        return response.json() 
    except requests.exceptions.RequestException as e : 
        return {"error" : str(e)} 
    
    
def get_customer_cart(customer_name): 
    try : 
        response = requests.get(f"{BASEURL}/cart/{customer_name}")
        response.raise_for_status() 
        return response.json() 
    except requests.exceptions.RequestException as e : 
        return {"error" : str(e)} 
    
def add_item_to_cart(customer_name, product_id, quantity):
    try:
        response = requests.post(
            f"{BASEURL}/cart/items",
            json={
                "customer_name": customer_name,
                "product_id": product_id,
                "quantity": quantity
            }
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}
    
def remove_cart_item(item_id) : 
    try : 
        response = requests.delete(f"{BASEURL}/cart/items/{item_id}") 
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        return {"error": str(e)} 
    

def clear_customer_cart(customer_name) : 
    try : 
        response = requests.delete(f"{BASEURL}/cart/clear/{customer_name}")
        response.raise_for_status()
        return response.json()
            
    except requests.exceptions.RequestException as e:
            return {"error": str(e)} 
        
def checkout_cart(customer_name, customer_phone=None):
    try:
        response = requests.post(
            f"{BASEURL}/orders/checkout",
            json={
                "customer_name": customer_name,
                "customer_phone": customer_phone
            }
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        error_details = (
            e.response.text if e.response is not None else str(e)
        )
        return {"error": str(e), "details": error_details}
    

    
def track_order(order_id):
    try:
        response = requests.get(f"{BASEURL}/orders/{order_id}")
        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

def cancel_order(order_id):
    try:
        response = requests.put(
            f"{BASEURL}/orders/{order_id}/cancel"
        )
        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}
    
