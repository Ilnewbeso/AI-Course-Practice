import gradio as gr
def greet(name, intensity):
    return "Hello" + name + "!" * int(intensity)

demo = gr.Interface(
    fn = greet,
    inputs = ["text", "slider"],
    outputs = "text",
)
demo.launch(share=True)


def sentence_builder(quantity, animal, countries, place, activity_list, morning):
    return f"""The {quantity} {animal}s from {" and ".join(countries)} went to the {place} 
    where they {" and ".join(activity_list)} until the {"morning" if morning else "night"}"""

demo = gr.Interface(
    sentence_builder,
    [
        gr.Slider(2, 20, value = 4, label="Count", info = "Choose between 2 and 20"),
        gr.Dropdown(
            ["cat", "dog", "fish", "bird"],
            label="Animal",
            info = "Will add more animals soon"),
        gr.CheckboxGroup(
            ["USA", "Canada", "Mexico", "Brazil"],
            label=" Countries",
            info = "Where are they from?"),
        gr.Radio(
            ["park", "zoo", "beach", "mountain"],
            label = "Location",
            info = "Where did they go?"),
        gr.Dropdown(
            ["ran", "swam", "ate", "slept"], value = ["swam", "slept"], multiselect = True,
            label = "Activity",
            info = "Lorem ipsum dolor sit amet, consectetur adipiscing elit." 
            "Sed auctor, nisl eget aliquam tincidunt, nunc nisl aliquet nunc, " 
            "eget aliquet nisl nisl eget nisl."),
        gr.Checkbox(
            label = "Morning",
            info = "Did they go in the morning?"),
    ], 
    "text",
    examples = [
        [2, "cat", ["USA", "Canada"], "park", ["ate", "swam"], True],
        [4, "dog", ["Mexico", "Brazil"], "zoo", ["ran", "slept"], False],
        [10, "fish", ["USA"], "beach", ["swam"], True],
        [8, "bird", ["Canada"], "mountain", ["ate", "slept"], False],
    ]
)

if __name__ == "__main__":
    demo.launch(share=True)