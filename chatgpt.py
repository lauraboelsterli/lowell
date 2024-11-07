
import base64

def encode_image(image_path):
  with open(image_path, "rb") as image_file:
    return base64.b64encode(image_file.read()).decode('utf-8')
  
def chatgpt(client, image_path):
    '''
    given an image chatgpt extracts relevant info from document and outputs all info defined in json_schema 
    returns infrom from given image in json 
    '''
    base64_image = encode_image(image_path)
    # how i want the chat output to be formatted  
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
    # this is the metadata i was talking about (which, when implemented would not be hardcoded 
    # but rather taken directly from the lowell web for each document/set of documents if there's multiple for one page)
    metadata = {
    "title": "Pluto Plate Envelope",
    "document_type": "Handwritten document",
    "format": "Handwritten document",
    "author": "Clyde Tombaugh",
    "date": "1930-02-18",
    "subject": "Pluto; Planet X; Astronomy; Planetary Discovery; Lowell Observatory; Tombaugh, Clyde; Flagstaff, Arizona.",
    "description": "This envelope held the original plates with the official discovery images of Pluto. Percival Lowell first began the search in 1905, but died just fourteen years before the discovery was made on February 18, 1930. The cover contains notes on the discovery recorded by Clyde Tombaugh, including the telescope used, the search process, and other astronomical objects included on the plate image. The very bottom of the envelope features an excited note inscribed by Clyde Tombaugh that reads, 'Planet 'X' (Pluto) at last found!!!'"
}

    # Update system content with the full metadata context
    system_content = f"""
    You are a helpful assistant analyzing historical astronomy documents.
    This document is titled "{metadata['title']}" and is a {metadata['format']} created by {metadata.get('author', 'unknown author')} on {metadata.get('date', 'unknown date')}.
    Subject keywords include: {metadata.get('subject', 'No subject keywords available')}.
    Description: {metadata.get('description', 'No additional description available')}.
    Focus on extracting specific astronomy-related terms, important dates, references to astronomical instruments, and any notable observations or inscriptions, especially in the context of the discovery of Pluto.
    """

    # this is th euser prompt that will be given 
    prompt_content = '''
    Extract the following from this astronomy archive document:
    - Metadata (Author, Date, Title)
    - A summary of the document's content.
    - Astronomy-related terms mentioned in the document.
    '''

    # Making the API call 
    # also, fyi, json_schem only works with models satrting with "gpt-4o"
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "system", "content": system_content},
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