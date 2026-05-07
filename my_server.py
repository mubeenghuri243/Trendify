from mcp.server.fastmcp import FastMCP
import httpx
mcp = FastMCP("Trendify")
@mcp.tool()

def get_all_products():
    """
    View all products from trendify store 
   
    """
    response=httpx.get("http://127.0.0.1:5000/api/view_products")
    return response.json()



@mcp.resource("products://all", mime_type="application/json")
def get_all_product_resources():
    """ View all  product data 
    """
    response=httpx.get("http://127.0.0.1:5000/api/view_products")
    return response.text



@mcp.prompt()
def  summarize_products():
    """Get summary of all Trendify products"""
    return "Please use get_all_products tool and summarize: total products, categories, price range"


if __name__ == "__main__":
    mcp.run(transport="streamable-http")