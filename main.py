import os
from openai import OpenAI
from dotenv import load_dotenv
import json
import sqlite3
import chatgpt as chat  # my own file imports

def get_docs(client, folder_path):
    '''
    will make this function to loop thorugh all data from lowell from each catalog/folder 
    but for now, as im building the proj and testing things, it's just an image path (so folder_path=image_path atm)
    '''
    chat_output = chat.chatgpt(client, folder_path)

    return chat_output 



def main():
    # Load environment variables from .env file
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key is None:
        raise ValueError("set the OPENAI_API_KEY in a .env file")
    client = OpenAI(api_key=api_key)
    # for this example + api call with the system paramter i was talking about is re the pluto envelope
    # which can be found on the lowell web on https://collectionslowellobservatory.omeka.net/items/show/1420 
    image_path = "testing_documents/pluto_envelope.jpg"

    response = get_docs(client, image_path)
    print(response )


    # once i get this to work, check batch processing for more effective api calling in large quantities 
main()