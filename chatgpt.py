
import base64

def encode_image(image_path):
  with open(image_path, "rb") as image_file:
    return base64.b64encode(image_file.read()).decode('utf-8')
  
def chatgpt(client, image_path):
    '''
    as i loop through each document call the chatgpt function to extract the text and return it in json format 
    also check the detail paramater to minimize tokens but make sure results are still accurate
    add response_format parameter 
    Make the request to the ChatGPT model with Vision capabilities api call or is it integrated cuz the documentation uses
    4o model without explicitly stating that theyre using the vision model 
    check if i wanna keep 'detail' as low or just remove the paramater 
    '''
    base64_image = encode_image(image_path)
    json_schema = {
    "name": "astronomy_archive_response",
    "schema": {
        "type": "object",
        "properties": {
            "metadata": {
                "type": "object",
                "properties": {
                    "author": {"type": "string"},
                    "date": {"type": "string"},
                    "title": {"type": "string"}
                },
                "required": ["author", "date", "title"],
                "additionalProperties": False
            },
            "summary": {"type": "string"},
            "astronomy_terms": {
                "type": "array",
                "items": {"type": "string"}
            }
        },
        "required": ["metadata", "summary", "astronomy_terms"],
        "additionalProperties": False
    },
    "strict": True
    }   

    prompt_content = '''
    Extract the following from this astronomy archive document:
    - Metadata (Author, Date, Title)
    - A summary of the document's content.
    - Astronomy-related terms mentioned in the document.
    '''

    # Make the API call with response_format using json_schema
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt_content,
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{base64_image}",
                            "detail": "low"
                        }
                    }
                ]
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": json_schema
        }
    )

    # print(response.choices[0].message.content)
    return response.choices[0].message.content