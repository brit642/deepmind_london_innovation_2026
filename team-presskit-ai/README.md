# Presskit AI

## The problem
How to allow marketing teams to generate press kits for movies, TV shows, and other media properties in a significantly faster way, staying true to the source material, and ensuring that the generated assets are of high quality and suitable for professional use? PresskitAI solved this with a multi-agent architecture 

## The vision

PresskitAI will work through the stages of the press kit generation process, with each agent having a specific role and responsibility. The agents are orchestrated by a central orchestrator agent ensures that the generated assets are of high quality and suitable for professional use.

![high level vision of the PresskitAI agent architecture](img/presskitAI.png)

![Target architecture of agents envisioned](img/presskit-arch.jpg)

## The demo
The demo shows the initial core structure and first poster generation.

The main workflow is:
- Run 'adk web' at the ADK subfolder (Note: this demo assumes ADK installation, including authentication with GCP and active billing project)
- Use ADK web interface to upload the main actor photo, and add in the chat box the list of actors and the plot summary. During the workshop, an imaginary crossover between "the last samurai" and "it" was used as test:

> ### Actors: 
>- (unknown actor, replace with a funny one)
>- brad pitt
>- tom cruise
>- scarlett johansson
> ### Plot:
>In 1877 Japan, Nathan Algren joins the last samurai to face a shapeshifting demon that awakens every 27 years. Taking the form of a terrifying Kabuki clown, the entity feeds on the warriors' trauma and the fear of their disappearing way of life. Steel and gunpowder prove useless against the creature, which stalks the misty bamboo forests with red paper umbrellas. Algren and Katsumoto must master "No Mind" to starve the beast of its power during a surreal final stand. The battle ends not with a conquest of land, but with the samurai slicing through their own nightmares to banish the clown forever.

The agent will then sumamrixe plot, rank actors, and feed this processed bits to the poster generator using nanobanana.

## Learnings

### Be careful with terms of use
Using google search to obtain images, and then attempting to use them for poster generation ended up being more challenging than anticipated, including being identified by Google as a violation of terms of use. The workaround was to ditch the use of google search and instead rely on the user to upload the images of the actors, and then use the poster agent to generate the poster.

### Nanobanana has a tendency to fail to load
The image generator part of the workflow may fail during eecution, the agent retries and most of the times it succedds, but it was a bit unreliable.

### Wording matters a lot
The poster generation agent responses much better with the wording 'you are a helpful editor' than 'you are a poster expert'. It was impressive to see how much that detail mattered.
