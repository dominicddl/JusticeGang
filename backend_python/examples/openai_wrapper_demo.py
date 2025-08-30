#!/usr/bin/env python3
"""
OpenAI Wrapper Demo

This script demonstrates the capabilities of the OpenAI wrapper built with LangChain.
It showcases various features including chat completions, streaming, prompt templates,
embeddings, and cost estimation.

Usage:
    python examples/openai_wrapper_demo.py

Requirements:
    - OPENAI_API_KEY environment variable must be set
    - All dependencies from requirements.txt must be installed
"""

import os
import asyncio
import time
from typing import List

# Set up the path to import from src
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from agents.openai_wrapper import (
    OpenAIWrapper,
    OpenAIModel,
    MessageRole,
    ChatMessage,
    CommonPrompts,
    create_default_wrapper,
    create_analysis_wrapper,
    create_creative_wrapper
)


async def demo_basic_completion():
    """Demonstrate basic prompt completion."""
    print("\n" + "="*50)
    print("DEMO: Basic Prompt Completion")
    print("="*50)
    
    wrapper = create_default_wrapper()
    
    response = await wrapper.complete_prompt(
        prompt="Explain the concept of artificial intelligence in simple terms.",
        temperature=0.7
    )
    
    print(f"Model: {response.model}")
    print(f"Response time: {response.response_time_ms}ms")
    print(f"Content:\n{response.content}")
    
    if response.usage:
        print(f"Token usage: {response.usage}")
        cost = wrapper.estimate_cost(
            response.usage.get('prompt_tokens', 0),
            response.usage.get('completion_tokens', 0)
        )
        print(f"Estimated cost: ${cost:.4f}")


async def demo_chat_conversation():
    """Demonstrate chat conversation with multiple messages."""
    print("\n" + "="*50)
    print("DEMO: Chat Conversation")
    print("="*50)
    
    wrapper = create_default_wrapper()
    
    messages = [
        ChatMessage(MessageRole.SYSTEM, "You are a helpful AI assistant specializing in technology."),
        ChatMessage(MessageRole.USER, "What is LangChain?"),
        ChatMessage(MessageRole.ASSISTANT, "LangChain is a framework for developing applications powered by language models."),
        ChatMessage(MessageRole.USER, "How can it be used with OpenAI?")
    ]
    
    response = await wrapper.complete_chat(messages)
    
    print(f"Model: {response.model}")
    print(f"Response time: {response.response_time_ms}ms")
    print(f"Response:\n{response.content}")


async def demo_streaming_response():
    """Demonstrate streaming response."""
    print("\n" + "="*50)
    print("DEMO: Streaming Response")
    print("="*50)
    
    wrapper = create_default_wrapper()
    
    messages = [
        ChatMessage(MessageRole.USER, "Write a short story about a robot learning to paint.")
    ]
    
    print("Streaming response:")
    print("-" * 30)
    
    full_response = ""
    async for chunk in wrapper.complete_chat_streaming(messages):
        if not chunk.is_final:
            print(chunk.content, end="", flush=True)
            full_response += chunk.content
        else:
            print("\n" + "-" * 30)
            print("Streaming complete!")


async def demo_prompt_templates():
    """Demonstrate prompt templates."""
    print("\n" + "="*50)
    print("DEMO: Prompt Templates")
    print("="*50)
    
    wrapper = create_analysis_wrapper()
    
    # Using built-in template
    summarization_template = CommonPrompts.get_summarization_template()
    
    long_text = """
    Artificial Intelligence (AI) refers to the simulation of human intelligence in machines 
    that are programmed to think and learn like humans. The term may also be applied to any 
    machine that exhibits traits associated with a human mind such as learning and 
    problem-solving. AI can be categorized into narrow AI, which is designed to perform 
    a narrow task, and general AI, which would have the ability to perform any intellectual 
    task that a human being can do. Current AI applications include speech recognition, 
    natural language processing, computer vision, and machine learning algorithms.
    """
    
    response = await wrapper.complete_with_template(
        template=summarization_template,
        variables={"text": long_text.strip()}
    )
    
    print("Original text length:", len(long_text))
    print(f"Summary:\n{response.content}")
    
    # Custom template
    custom_template = wrapper.create_prompt_template(
        template_string="Translate the following {source_language} text to {target_language}:\n\n{text}",
        input_variables=["source_language", "target_language", "text"]
    )
    
    response2 = await wrapper.complete_with_template(
        template=custom_template,
        variables={
            "source_language": "English",
            "target_language": "Spanish",
            "text": "Hello, how are you today?"
        }
    )
    
    print(f"\nTranslation:\n{response2.content}")


async def demo_different_models():
    """Demonstrate different OpenAI models."""
    print("\n" + "="*50)
    print("DEMO: Different Models")
    print("="*50)
    
    wrapper = OpenAIWrapper()
    
    prompt = "Explain quantum computing in one sentence."
    models_to_test = [OpenAIModel.GPT_3_5_TURBO, OpenAIModel.GPT_4_TURBO]
    
    for model in models_to_test:
        print(f"\nTesting {model.value}:")
        print("-" * 30)
        
        start_time = time.time()
        response = await wrapper.complete_prompt(
            prompt=prompt,
            model=model,
            temperature=0.7
        )
        
        print(f"Response: {response.content}")
        print(f"Response time: {response.response_time_ms}ms")


async def demo_embeddings():
    """Demonstrate text embeddings."""
    print("\n" + "="*50)
    print("DEMO: Text Embeddings")
    print("="*50)
    
    wrapper = create_default_wrapper()
    
    # Single text embedding
    text = "Machine learning is a subset of artificial intelligence."
    embedding = await wrapper.generate_embeddings(text)
    
    print(f"Text: {text}")
    print(f"Embedding dimensions: {len(embedding)}")
    print(f"First 5 values: {embedding[:5]}")
    
    # Multiple texts
    texts = [
        "Natural language processing",
        "Computer vision",
        "Robotics and automation"
    ]
    
    embeddings = await wrapper.generate_embeddings(texts)
    print(f"\nGenerated embeddings for {len(texts)} texts")
    print(f"Each embedding has {len(embeddings[0])} dimensions")


async def demo_compliance_analysis():
    """Demonstrate compliance analysis using the compliance template."""
    print("\n" + "="*50)
    print("DEMO: Compliance Analysis")
    print("="*50)
    
    wrapper = create_analysis_wrapper()
    
    # Use the compliance analysis template
    compliance_template = CommonPrompts.get_compliance_analysis_template()
    
    # Mock feature data
    feature_data = {
        "jurisdiction": "California, USA",
        "feature_name": "User Location Tracking",
        "feature_description": "Tracks user location for personalized content delivery and analytics",
        "category": "Data Collection",
        "regulatory_context": "CCPA (California Consumer Privacy Act) applies to personal information collection."
    }
    
    # Create a chain with the template
    llm = wrapper._get_llm(temperature=0.1)  # Low temperature for consistent analysis
    chain = compliance_template | llm | wrapper.output_parser
    
    response = await chain.ainvoke(feature_data)
    
    print("Compliance Analysis Result:")
    print("-" * 30)
    print(response)


async def demo_cost_estimation():
    """Demonstrate token counting and cost estimation."""
    print("\n" + "="*50)
    print("DEMO: Cost Estimation")
    print("="*50)
    
    wrapper = create_default_wrapper()
    
    sample_texts = [
        "Hello world!",
        "This is a medium-length sentence that contains more words and should use more tokens.",
        """This is a much longer text that spans multiple sentences and contains significantly 
        more content. It's designed to demonstrate how token counting works with larger inputs 
        and how costs scale with usage. When building applications that use AI extensively, 
        it's important to monitor and estimate costs to manage expenses effectively."""
    ]
    
    print("Token counting and cost estimation:")
    print("-" * 40)
    
    for i, text in enumerate(sample_texts, 1):
        token_count = wrapper.count_tokens(text)
        
        # Estimate cost for different models
        for model in [OpenAIModel.GPT_3_5_TURBO, OpenAIModel.GPT_4_TURBO]:
            estimated_cost = wrapper.estimate_cost(
                input_tokens=token_count,
                output_tokens=token_count,  # Assume same for output
                model=model
            )
            
            print(f"Text {i} ({len(text)} chars, ~{token_count} tokens)")
            print(f"  {model.value}: ${estimated_cost:.6f}")
        print()


async def demo_error_handling():
    """Demonstrate error handling."""
    print("\n" + "="*50)
    print("DEMO: Error Handling")
    print("="*50)
    
    # Create wrapper with invalid API key to demonstrate error handling
    try:
        invalid_wrapper = OpenAIWrapper(api_key="invalid_key")
        await invalid_wrapper.complete_prompt("Test")
    except Exception as e:
        print(f"Expected error with invalid API key: {type(e).__name__}")
        print(f"Error message: {str(e)}")
    
    # Demonstrate handling with no API key
    try:
        # Temporarily remove API key
        original_key = os.environ.get("OPENAI_API_KEY")
        if original_key:
            del os.environ["OPENAI_API_KEY"]
        
        no_key_wrapper = OpenAIWrapper()
    except ValueError as e:
        print(f"\nExpected error with no API key: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        
        # Restore API key
        if original_key:
            os.environ["OPENAI_API_KEY"] = original_key


async def main():
    """Run all demos."""
    print("OpenAI Wrapper Demo")
    print("==================")
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY environment variable not set!")
        print("Please set your OpenAI API key and try again.")
        return
    
    print("✅ OpenAI API key found!")
    
    # Run demos
    demos = [
        demo_basic_completion,
        demo_chat_conversation,
        demo_streaming_response,
        demo_prompt_templates,
        demo_different_models,
        demo_embeddings,
        demo_compliance_analysis,
        demo_cost_estimation,
        demo_error_handling
    ]
    
    for demo in demos:
        try:
            await demo()
            await asyncio.sleep(1)  # Small delay between demos
        except Exception as e:
            print(f"\n❌ Demo {demo.__name__} failed: {e}")
    
    print("\n" + "="*50)
    print("Demo completed!")
    print("="*50)


if __name__ == "__main__":
    asyncio.run(main())
