"""Streamlit frontend for the CI/CD Pipeline Generator.

Interacts with a local Ollama instance to turn natural-language descriptions
into platform-specific pipeline configurations.
"""

import streamlit as st

from config import DEFAULT_MODEL, OLLAMA_BASE_URL, PLATFORMS
from generators.pipeline_generator import generate_pipeline
from llm_client import OllamaClient
from validators.syntax_checker import validate_content

st.set_page_config(page_title="CI/CD Pipeline Generator", layout="wide")

st.title("CI/CD Pipeline Generator")
st.markdown("Describe the pipeline you want, pick a platform, and let the LLM generate it for you.")

with st.sidebar:
    st.header("Settings")
    ollama_url = st.text_input("Ollama Base URL", value=OLLAMA_BASE_URL)
    client = OllamaClient(base_url=ollama_url)

    # Fetch models on load so the dropdown is populated immediately.
    models = []
    if st.button("Refresh Models"):
        with st.spinner("Fetching models..."):
            models = client.list_models()
        if not models:
            st.warning("No models found. Make sure Ollama is running and has models pulled.")
        else:
            st.success(f"Found {len(models)} model(s)")
    else:
        models = client.list_models()

    if models:
        model = st.selectbox(
            "Model",
            options=models,
            index=models.index(DEFAULT_MODEL) if DEFAULT_MODEL in models else 0,
        )
    else:
        # Fall back to free-text input when Ollama is unreachable.
        model = st.text_input("Model", value=DEFAULT_MODEL)
        st.info("Enter a model name manually if Ollama is not reachable.")

    platform = st.selectbox(
        "Platform",
        options=PLATFORMS,
        format_func=lambda p: f"{p.name} ({p.description})",
    )

    st.markdown("---")
    st.markdown("### About")
    st.markdown("Generates CI/CD configurations using an LLM via Ollama.")

st.subheader("Request")
with st.form("pipeline_form"):
    user_request = st.text_area(
        "Describe your pipeline",
        height=200,
        placeholder=(
            "e.g., Create a Python pipeline that installs dependencies, runs linting with ruff, "
            "runs pytest unit tests, performs a security scan with bandit, runs end-to-end tests, "
            "and deploys to AWS Lambda."
        ),
    )
    submitted = st.form_submit_button("Generate Pipeline")

if submitted and not user_request.strip():
    st.error("Please describe the pipeline you want to generate.")

if submitted and user_request.strip():
    st.subheader(f"Generated {platform.name} Pipeline")
    output_area = st.empty()
    full_response_parts = []

    try:
        # Stream tokens so the user sees output as it is generated.
        for token in generate_pipeline(
            platform_id=platform.id,
            user_request=user_request,
            model=model,
            base_url=ollama_url,
        ):
            full_response_parts.append(token)
            output_area.code(
                "".join(full_response_parts),
                language="yaml" if platform.file_extension in ("yml", "yaml") else platform.file_extension,
            )
    except Exception as e:
        st.error(f"Generation failed: {e}")
        st.stop()

    final_output = "".join(full_response_parts)

    # Validate syntax so the user knows immediately if the LLM produced broken YAML/JSON.
    is_valid, message = validate_content(final_output, platform.file_extension)
    if is_valid:
        st.success(message)
    else:
        st.warning(message)

    st.download_button(
        label=f"Download {platform.default_filename}",
        data=final_output,
        file_name=platform.default_filename.split("/")[-1],
        mime="text/plain",
    )
