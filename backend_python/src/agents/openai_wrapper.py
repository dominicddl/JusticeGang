import os
import json
import time
import asyncio
import logging
from typing import Optional, List, Dict, Any, Union, AsyncGenerator, Callable
from dataclasses import dataclass
from enum import Enum

# LangChain imports
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.prompts import PromptTemplate, ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate
from langchain.schema import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain.schema.output_parser import StrOutputParser
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from langchain.callbacks.base import AsyncCallbackHandler

# OpenAI direct imports for advanced functionality
import openai
from openai.types.chat import ChatCompletion
from openai.types.chat.chat_completion_chunk import ChatCompletionChunk

logger = logging.getLogger(__name__)


class OpenAIModel(Enum):
    """Supported OpenAI models with their identifiers."""
    GPT_4_TURBO = "gpt-4-turbo-preview"
    GPT_4 = "gpt-4"
    GPT_4_32K = "gpt-4-32k"
    GPT_3_5_TURBO = "gpt-3.5-turbo"
    GPT_3_5_TURBO_16K = "gpt-3.5-turbo-16k"


class MessageRole(Enum):
    """Message roles for chat completion."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class ChatMessage:
    """Structured chat message."""
    role: MessageRole
    content: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class CompletionResponse:
    """Structured response from OpenAI completion."""
    content: str
    model: str
    usage: Optional[Dict[str, Any]] = None
    finish_reason: Optional[str] = None
    response_time_ms: Optional[int] = None


@dataclass
class StreamingResponse:
    """Streaming response chunk."""
    content: str
    is_final: bool = False
    usage: Optional[Dict[str, Any]] = None


class CustomStreamingCallback(AsyncCallbackHandler):
    """Custom callback handler for streaming responses."""
    
    def __init__(self, callback_func: Optional[Callable[[str], None]] = None):
        self.callback_func = callback_func
        self.tokens = []
    
    async def on_llm_new_token(self, token: str, **kwargs) -> None:
        """Called when a new token is generated."""
        self.tokens.append(token)
        if self.callback_func:
            self.callback_func(token)


class OpenAIWrapper:
    """
    Comprehensive OpenAI wrapper using LangChain for various AI operations.
    
    This wrapper provides:
    - Chat completions with different models
    - Streaming responses
    - Prompt template management
    - Token counting and cost estimation
    - Error handling and retry logic
    - Embeddings generation
    """
    
    # Token pricing per 1K tokens (as of knowledge cutoff)
    TOKEN_PRICING = {
        "gpt-4-turbo-preview": {"input": 0.01, "output": 0.03},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-32k": {"input": 0.06, "output": 0.12},
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
        "gpt-3.5-turbo-16k": {"input": 0.003, "output": 0.004},
    }
    
    def __init__(
        self, 
        api_key: Optional[str] = None,
        default_model: OpenAIModel = OpenAIModel.GPT_4_TURBO,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        request_timeout: int = 60,
        max_retries: int = 3
    ):
        """
        Initialize the OpenAI wrapper.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            default_model: Default model to use for completions
            temperature: Default temperature for responses (0.0-2.0)
            max_tokens: Maximum tokens in response
            request_timeout: Request timeout in seconds
            max_retries: Maximum number of retries on failure
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.default_model = default_model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.request_timeout = request_timeout
        self.max_retries = max_retries
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        
        # Initialize LangChain LLM
        self._llm_cache: Dict[str, ChatOpenAI] = {}
        self.output_parser = StrOutputParser()
        
        # Initialize OpenAI client for direct API access
        openai.api_key = self.api_key
        
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=self.api_key,
            model="text-embedding-ada-002"
        )
        
        logger.info(f"OpenAI wrapper initialized with model: {default_model.value}")
    
    def _get_llm(
        self, 
        model: Optional[OpenAIModel] = None, 
        temperature: Optional[float] = None,
        streaming: bool = False,
        callbacks: Optional[List[AsyncCallbackHandler]] = None
    ) -> ChatOpenAI:
        """
        Get or create a ChatOpenAI instance with specified parameters.
        
        Args:
            model: Model to use
            temperature: Temperature override
            streaming: Enable streaming mode
            callbacks: Callback handlers for streaming
            
        Returns:
            ChatOpenAI: Configured LangChain LLM instance
        """
        model = model or self.default_model
        temperature = temperature if temperature is not None else self.temperature
        
        cache_key = f"{model.value}_{temperature}_{streaming}"
        
        if cache_key not in self._llm_cache:
            self._llm_cache[cache_key] = ChatOpenAI(
                model_name=model.value,
                temperature=temperature,
                max_tokens=self.max_tokens,
                request_timeout=self.request_timeout,
                max_retries=self.max_retries,
                openai_api_key=self.api_key,
                streaming=streaming,
                callbacks=callbacks or []
            )
        
        return self._llm_cache[cache_key]
    
    async def complete_chat(
        self,
        messages: List[ChatMessage],
        model: Optional[OpenAIModel] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        include_usage: bool = True
    ) -> CompletionResponse:
        """
        Complete a chat conversation.
        
        Args:
            messages: List of chat messages
            model: Model to use for completion
            temperature: Temperature override
            max_tokens: Max tokens override
            include_usage: Include usage statistics in response
            
        Returns:
            CompletionResponse: Structured response
        """
        start_time = time.time()
        
        try:
            # Convert to LangChain messages
            langchain_messages = self._convert_to_langchain_messages(messages)
            
            # Get LLM instance
            llm = self._get_llm(model, temperature)
            if max_tokens:
                llm.max_tokens = max_tokens
            
            # Generate response
            response = await llm.ainvoke(langchain_messages)
            
            # Calculate response time
            response_time_ms = int((time.time() - start_time) * 1000)
            
            # Extract usage information if available
            usage = None
            if include_usage and hasattr(response, 'response_metadata'):
                usage = response.response_metadata.get('token_usage', {})
            
            return CompletionResponse(
                content=response.content,
                model=(model or self.default_model).value,
                usage=usage,
                response_time_ms=response_time_ms
            )
            
        except Exception as e:
            logger.error(f"Chat completion failed: {e}")
            raise Exception(f"Chat completion error: {str(e)}")
    
    async def complete_chat_streaming(
        self,
        messages: List[ChatMessage],
        callback: Optional[Callable[[str], None]] = None,
        model: Optional[OpenAIModel] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[StreamingResponse, None]:
        """
        Complete a chat conversation with streaming response.
        
        Args:
            messages: List of chat messages
            callback: Optional callback for each token
            model: Model to use for completion
            temperature: Temperature override
            max_tokens: Max tokens override
            
        Yields:
            StreamingResponse: Streaming response chunks
        """
        try:
            # Set up streaming callback
            streaming_callback = CustomStreamingCallback(callback)
            
            # Convert to LangChain messages
            langchain_messages = self._convert_to_langchain_messages(messages)
            
            # Get streaming LLM instance
            llm = self._get_llm(model, temperature, streaming=True, callbacks=[streaming_callback])
            if max_tokens:
                llm.max_tokens = max_tokens
            
            # Stream the response
            async for chunk in llm.astream(langchain_messages):
                yield StreamingResponse(
                    content=chunk.content,
                    is_final=False
                )
            
            # Send final response
            yield StreamingResponse(
                content="",
                is_final=True,
                usage=None  # Usage not available in streaming mode
            )
            
        except Exception as e:
            logger.error(f"Streaming chat completion failed: {e}")
            raise Exception(f"Streaming chat completion error: {str(e)}")
    
    async def complete_prompt(
        self,
        prompt: str,
        model: Optional[OpenAIModel] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system_message: Optional[str] = None
    ) -> CompletionResponse:
        """
        Complete a simple prompt.
        
        Args:
            prompt: User prompt
            model: Model to use
            temperature: Temperature override
            max_tokens: Max tokens override
            system_message: Optional system message
            
        Returns:
            CompletionResponse: Structured response
        """
        messages = []
        
        if system_message:
            messages.append(ChatMessage(MessageRole.SYSTEM, system_message))
        
        messages.append(ChatMessage(MessageRole.USER, prompt))
        
        return await self.complete_chat(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
    
    async def complete_with_template(
        self,
        template: PromptTemplate,
        variables: Dict[str, Any],
        model: Optional[OpenAIModel] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> CompletionResponse:
        """
        Complete using a LangChain prompt template.
        
        Args:
            template: LangChain prompt template
            variables: Variables for the template
            model: Model to use
            temperature: Temperature override
            max_tokens: Max tokens override
            
        Returns:
            CompletionResponse: Structured response
        """
        try:
            # Format the prompt
            formatted_prompt = template.format(**variables)
            
            return await self.complete_prompt(
                prompt=formatted_prompt,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
        except Exception as e:
            logger.error(f"Template completion failed: {e}")
            raise Exception(f"Template completion error: {str(e)}")
    
    async def generate_embeddings(
        self, 
        texts: Union[str, List[str]]
    ) -> Union[List[float], List[List[float]]]:
        """
        Generate embeddings for text(s).
        
        Args:
            texts: Single text or list of texts
            
        Returns:
            Embeddings as list(s) of floats
        """
        try:
            if isinstance(texts, str):
                return await self.embeddings.aembed_query(texts)
            else:
                return await self.embeddings.aembed_documents(texts)
                
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise Exception(f"Embedding generation error: {str(e)}")
    
    def estimate_cost(
        self, 
        input_tokens: int, 
        output_tokens: int, 
        model: Optional[OpenAIModel] = None
    ) -> float:
        """
        Estimate the cost of a request.
        
        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            model: Model used (defaults to default_model)
            
        Returns:
            Estimated cost in USD
        """
        model = model or self.default_model
        pricing = self.TOKEN_PRICING.get(model.value, {"input": 0, "output": 0})
        
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        
        return input_cost + output_cost
    
    def count_tokens(self, text: str, model: Optional[OpenAIModel] = None) -> int:
        """
        Estimate token count for text (approximate).
        
        Args:
            text: Text to count tokens for
            model: Model to estimate for
            
        Returns:
            Estimated token count
        """
        # Simple approximation: ~4 chars per token
        # For production use, consider using tiktoken library
        return len(text) // 4
    
    def _convert_to_langchain_messages(self, messages: List[ChatMessage]) -> List[BaseMessage]:
        """Convert ChatMessage objects to LangChain message objects."""
        langchain_messages = []
        
        for message in messages:
            if message.role == MessageRole.SYSTEM:
                langchain_messages.append(SystemMessage(content=message.content))
            elif message.role == MessageRole.USER:
                langchain_messages.append(HumanMessage(content=message.content))
            elif message.role == MessageRole.ASSISTANT:
                langchain_messages.append(AIMessage(content=message.content))
        
        return langchain_messages
    
    @staticmethod
    def create_prompt_template(
        template_string: str,
        input_variables: List[str]
    ) -> PromptTemplate:
        """
        Create a LangChain prompt template.
        
        Args:
            template_string: Template string with {variable} placeholders
            input_variables: List of variable names
            
        Returns:
            PromptTemplate: LangChain prompt template
        """
        return PromptTemplate(
            template=template_string,
            input_variables=input_variables
        )
    
    @staticmethod
    def create_chat_prompt_template(
        system_template: Optional[str] = None,
        human_template: Optional[str] = None,
        input_variables: Optional[List[str]] = None
    ) -> ChatPromptTemplate:
        """
        Create a chat prompt template.
        
        Args:
            system_template: System message template
            human_template: Human message template
            input_variables: List of variable names
            
        Returns:
            ChatPromptTemplate: LangChain chat prompt template
        """
        messages = []
        
        if system_template:
            messages.append(SystemMessagePromptTemplate.from_template(system_template))
        
        if human_template:
            messages.append(HumanMessagePromptTemplate.from_template(human_template))
        
        return ChatPromptTemplate.from_messages(messages)


# Common prompt templates for reuse
class CommonPrompts:
    """Collection of common prompt templates."""
    
    @staticmethod
    def get_summarization_template() -> PromptTemplate:
        """Get a text summarization template."""
        return PromptTemplate(
            template="""Please summarize the following text in a concise manner:

Text: {text}

Summary:""",
            input_variables=["text"]
        )
    
    @staticmethod
    def get_analysis_template() -> PromptTemplate:
        """Get a text analysis template."""
        return PromptTemplate(
            template="""Analyze the following text for {analysis_type}:

Text: {text}

Analysis:""",
            input_variables=["text", "analysis_type"]
        )
    
    @staticmethod
    def get_qa_template() -> PromptTemplate:
        """Get a question-answering template."""
        return PromptTemplate(
            template="""Context: {context}

Question: {question}

Answer:""",
            input_variables=["context", "question"]
        )
    
    @staticmethod
    def get_compliance_analysis_template() -> ChatPromptTemplate:
        """Get a compliance analysis chat template."""
        system_template = """You are a specialized AI compliance analyst. Analyze the provided feature for regulatory compliance requirements in the specified jurisdiction."""
        
        human_template = """Jurisdiction: {jurisdiction}

Feature Details:
- Name: {feature_name}
- Description: {feature_description}
- Category: {category}

Regulatory Context:
{regulatory_context}

Please provide a compliance analysis including:
1. Compliance requirements (if any)
2. Risk assessment
3. Recommendations
4. Relevant regulations"""
        
        return OpenAIWrapper.create_chat_prompt_template(
            system_template=system_template,
            human_template=human_template,
            input_variables=["jurisdiction", "feature_name", "feature_description", "category", "regulatory_context"]
        )


# Example usage and factory functions
def create_default_wrapper() -> OpenAIWrapper:
    """Create a default OpenAI wrapper instance."""
    return OpenAIWrapper(
        default_model=OpenAIModel.GPT_4_TURBO,
        temperature=0.7,
        max_tokens=2000
    )


def create_analysis_wrapper() -> OpenAIWrapper:
    """Create an OpenAI wrapper optimized for analysis tasks."""
    return OpenAIWrapper(
        default_model=OpenAIModel.GPT_4_TURBO,
        temperature=0.1,  # Low temperature for consistent analysis
        max_tokens=4000
    )


def create_creative_wrapper() -> OpenAIWrapper:
    """Create an OpenAI wrapper optimized for creative tasks."""
    return OpenAIWrapper(
        default_model=OpenAIModel.GPT_4,
        temperature=1.2,  # Higher temperature for creativity
        max_tokens=3000
    )
