from pydantic import BaseModel, Field

class Deck(BaseModel):
    id   : int = Field(ge=0)
    name : str = Field(default="-", min_length=1)
