import os

from dotenv import load_dotenv
from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from google.adk.tools import google_search


from google.adk.apps import App
from google.adk.plugins.save_files_as_artifacts_plugin import \
    SaveFilesAsArtifactsPlugin
from google.adk.tools.load_artifacts_tool import load_artifacts_tool
from google.adk.agents.callback_context import CallbackContext
from typing import Optional
from google.genai import types
from google.adk.tools.tool_context import ToolContext
from google.adk.agents.llm_agent import Agent
from google import genai

load_dotenv(override=True)
GEMINI_MODEL = os.getenv("GEMINI_MODEL")
GEMINI_IMAGE_MODEL = os.getenv("GEMINI_IMAGE_MODEL")
PROJECT_ID=os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION=os.getenv("GOOGLE_CLOUD_LOCATION")
POSTER_FILE_NAME="poster.png"


async def create_poster_callback(callback_context: CallbackContext) -> Optional[types.Content]:
    artifact = await callback_context.load_artifact(filename=POSTER_FILE_NAME)
    return types.Content(
        parts=[artifact],
        role="model",
    )

async def create_poster(tool_context: ToolContext, movie_plot: str):
    """Takes the first image from the uploaded artifacts
    """
    available_files = await tool_context.list_artifacts()

    if not len(available_files):
        return "There are no images uploaded"

    artifact_part = await tool_context.load_artifact(available_files[0])

    client = genai.Client(vertexai=True, 
            project=PROJECT_ID, 
            location=LOCATION
        )

    content_parts = [artifact_part, types.Part.from_text(
        text=f"You are a helpful image editor artist. Create aposter using the image provided and this plot: {movie_plot}")    
    ]
    contents = [
        types.Content(
            role="user",
            parts=content_parts,
        ),
    ]
    generate_content_config = types.GenerateContentConfig(
        response_modalities=[
            "IMAGE",
            "TEXT",
        ],
    )
    response = client.models.generate_content(
        model=GEMINI_IMAGE_MODEL,
        contents=contents,
        config=generate_content_config,
    )

    for cd in response.candidates:
        for p in cd.content.parts:
            if p.inline_data is None:
                # Skip this part, as it does not have inline data (and thus it's not an image)
                continue

            if p.inline_data.mime_type == "image/png":
                # Save the artifact with the hardcoded name.
                await tool_context.save_artifact(
                    filename=POSTER_FILE_NAME,
                    artifact=p,
                )
                return f"Success. Image saved as artifact: {POSTER_FILE_NAME}"

    return "No image was generated"


phase2_agent = Agent(
    model=GEMINI_MODEL,
    name='phase2_agent',
    description='a poster maker',
    instruction=(
        """You are a cinema poster generator expert. Your job is to generate a poster for the movie that can be used in theatrical releases and later exported for social media. Ensure the poster reflects the plot.

    Input: 
    
    1. Photo of the actor:
    2. Plot of the movie: {plot_summary}

    Output *only* the image of the poster of the movie

Use the `create_poster` tool to generate a new image, then return it in your response."""
    ),
    tools=[create_poster, load_artifacts_tool],
    after_agent_callback=create_poster_callback,
)
#actors


rank_actors_agent = LlmAgent(
    name="rank_actors_agent",
    model=GEMINI_MODEL,
    instruction="""You are a cinema history expert that especializes in determining which actors are most popular and impactful for movies.
          Output *only* the ranked list of actors.
          """,
    description="performs a ranking of the actors based on internal model knowledge",
    output_key="ranked_actors",
)

#actors_photos_agent = LlmAgent(
#    name="actors_photos_agent",
#    model=GEMINI_MODEL,
#    instruction="""You are a helpful assistant that uses the Google Image Search tool to get actor photos. 
#        The list of actors, ranked by a fellow expert, is 
#        {ranked_actors}
#        Use the `Google Image Search` tool to find the relevant reference photos for the top actor of the list.
#        Output *only* the photo.
#        """,
#    description="Searches for information using Google Search.",
#    tools=[google_search],
#    output_key="actor_photos",
#)

actors_agent = SequentialAgent(
    name="actors_agent",
    sub_agents=[rank_actors_agent],#, actors_photos_agent],
    description="A chain that orchestrates the generation of all relevant press media assets for the movie elements being presented as input: video fragment, plot and list of actors"
)


plot_summary_agent = LlmAgent(
    name="plot_summary_agent",
    model=GEMINI_MODEL,
    instruction="""You are a cinema copywriting expert that especializes in summarizing.
          Output *only* the plot summary.
          """,
    description="performs a summary of the plot",
    output_key="plot_summary",
)

#keyframe_agent = LlmAgent(
#    name="keyframe_agent",
#    model=GEMINI_IMAGE_MODEL,
#    instruction="""You are a cinema keyframe generator expert. 
    
#    Your job is to examine input sequences and generate a representative keyframe for the movie. 
    
#    Stay closely faithful to the source material, in style, aesthetics, and tone, even if it risks looking like a plain frame extraction.

#    Input: 
#    1. Sequence video, in user's question
#    2. Plot of the movie, in user's question 

#    Output
#    the keyframe representing the movie, avoiding spolers form the plot, but still illustrating it reasonably. 
#    """,
#    description="an agent that creartes key frames",
#    output_key="keyframe",
#)



# Parallel Search Agent
phase1_agent = ParallelAgent(
    name="Phase1_Agent",
    sub_agents=[ actors_agent,plot_summary_agent],#,keyframe_agent ],
    description="the first step agent creates indidual elements base don the intial inputs for the movie",
)


fakephase2_agent = LlmAgent(
    name="phase2_agent",
    model=GEMINI_IMAGE_MODEL,
    instruction="""You are a cinema poster generator expert. Your job is to generate a poster for the movie that can be used in theatrical releases and later exported for social media.

    Input: 
    
    1. Photo of the actor
    2. Plot of the movie

    Output *only* the image of the poster of the movie
    """,
    description="phase 2",
)


# The root_agent is now a Sequential Agent
# It first runs the parallel search, then passes its combined
# output to the supervisor agent for the final comparison.
root_agent = SequentialAgent(
    name="presskitAI_Agent",
    sub_agents=[phase1_agent, phase2_agent],
    description="A chain that orchestrates the generation of all relevant press media assets for the movie elements being presented as input: video fragment, plot and list of actors"
)

app = App(
    name="presskitAI_multiagent",
    root_agent=root_agent,
    plugins=[SaveFilesAsArtifactsPlugin()],
)
