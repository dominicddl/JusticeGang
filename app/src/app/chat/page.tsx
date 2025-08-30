"use client";

import { useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import {
  MapPin,
  Bell,
  MessageSquare,
  ExternalLink,
  Paperclip,
  Send,
  Building2,
  Upload,
  FileText,
  HelpCircle,
} from "lucide-react";

interface ChatMessage {
  id: string;
  type: "user" | "assistant";
  content: string;
  timestamp: string;
  attachments?: string[];
}

const suggestedQuestions = [
  "What compliance docs do I need for a payment feature?",
  "How do age verification requirements vary by region?",
  "What geo-restrictions apply to user data collection?",
  "Help me document a location-based feature",
];

type ChatRequest = {
  user_id: string;
  jurisdiction: string;
  category?: string;
  message: string;
};

const fetchChatResponse = async (input: ChatRequest) => {
  console.log(process.env.NEXT_PUBLIC_BACKEND_URL + "/api/chat/message");
  console.log(JSON.stringify(input));
  const response = await fetch(
    process.env.NEXT_PUBLIC_BACKEND_URL + "/api/chat/message",
    {
      headers: {
        "Content-Type": "application/json",
      },
      method: "POST",
      body: JSON.stringify(input),
    }
  );
  console.log(response);
  return response.json();
};

type FileUploadRequest = {
  user_id: string;
  jurisdiction: string;
  description: string;
  category?: string;
  file: File;
};

const fetchFileUploadResponse = async (input: FileUploadRequest) => {
  const response = await fetch(
    process.env.NEXT_PUBLIC_BACKEND_URL + "/api/chat/upload",
    {
      method: "POST",
      body: JSON.stringify(input),
    }
  );
  return response.json();
};

export default function ChatPage() {
  const [userLocation] = useState("San Francisco, United States");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "1",
      type: "assistant",
      content:
        "Hello! I'm your AI compliance assistant. I can help you gather feature artifacts for better compliance analysis. What feature would you like to document?",
      timestamp: "00:22",
    },
  ]);
  const [inputValue, setInputValue] = useState("");
  const [attachments, setAttachments] = useState<File[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSendMessage = async () => {
    console.log("handleSendMessage", loading);
    if (!inputValue.trim()) return;
    if (loading) return;
    setLoading(true);
    try {
      const newMessage: ChatMessage = {
        id: Date.now().toString(),
        type: "user",
        content: inputValue,
        timestamp: new Date().toLocaleTimeString("en-US", {
          hour: "2-digit",
          minute: "2-digit",
          hour12: false,
        }),
      };

      setMessages((prev) => [...prev, newMessage]);
      setInputValue("");

      setTimeout(() => {
        const aiResponse: ChatMessage = {
          id: (Date.now() + 1).toString(),
          type: "assistant",
          content:
            "I've received your feature description. Please wait while the backend processes your request.",
          timestamp: new Date().toLocaleTimeString("en-US", {
            hour: "2-digit",
            minute: "2-digit",
            hour12: false,
          }),
        };
        setMessages((prev) => [...prev, aiResponse]);
      }, 1000);

      const input: ChatRequest = {
        user_id: "123e4567-e89b-12d3-a456-426614174000",
        jurisdiction: "US",
        message: inputValue,
      };
      const response = await fetchChatResponse(input);
      console.log(response);

      // Simulate AI response

      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          type: "assistant",
          content: response.message,
          timestamp: new Date().toLocaleTimeString("en-US", {
            hour: "2-digit",
            minute: "2-digit",
            hour12: false,
          }),
        },
      ]);
    } catch (error) {
      console.error(error);
    } finally {
      setTimeout(() => {
        setLoading(false);
      }, 1000);
    }
  };

  const handleFileUpload = async (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    if (loading) return;

    setLoading(true);
    try {
      const files = Array.from(event.target.files || []);
      setAttachments((prev) => [...prev, ...files]);
      const input: FileUploadRequest = {
        user_id: "123e4567-e89b-12d3-a456-426614174000",
        jurisdiction: "US",
        description: "Test description",
        category: "other",
        file: files[0],
      };
      const response = await fetchFileUploadResponse(input);
      console.log(response);
      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          type: "assistant",
          content: response.message,
          timestamp: new Date().toLocaleTimeString("en-US", {
            hour: "2-digit",
            minute: "2-digit",
            hour12: false,
          }),
        },
      ]);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestedQuestion = (question: string) => {
    setInputValue(question);
  };

  return (
    <div className="flex-1 bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-8 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h1 className="text-2xl font-bold text-gray-900">
              Justice Gang Dashboard
            </h1>
            <div className="flex items-center space-x-2 text-gray-600">
              <MapPin className="h-4 w-4" />
              <span>{userLocation}</span>
            </div>
          </div>
          <div className="flex items-center space-x-4">
            <Button variant="ghost" size="icon" className="relative">
              <Bell className="h-5 w-5" />
              <div className="absolute -top-1 -right-1 h-3 w-3 bg-red-500 rounded-full"></div>
            </Button>
            <div className="flex items-center space-x-3">
              <div className="h-8 w-8 bg-gray-300 rounded-full"></div>
              <div>
                <p className="text-sm font-medium text-gray-900">Alex Chen</p>
                <p className="text-xs text-gray-500">test@test</p>
              </div>
              <Button variant="ghost" size="icon">
                <ExternalLink className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="p-8">
        {/* Chat Interface */}
        <Card className="max-w-4xl mx-auto">
          <CardHeader className="text-center">
            <div className="flex items-center justify-center space-x-3 mb-2">
              <div className="h-10 w-10 bg-purple-100 rounded-lg flex items-center justify-center">
                <Building2 className="h-6 w-6 text-purple-600" />
              </div>
              <div>
                <CardTitle className="text-2xl">
                  AI Compliance Assistant
                </CardTitle>
                <CardDescription className="text-base">
                  Collect feature artifacts for enhanced compliance analysis.
                </CardDescription>
              </div>
            </div>
          </CardHeader>

          <CardContent>
            {/* Chat Messages */}
            <div className="space-y-4 mb-6 max-h-96 overflow-y-auto">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex ${message.type === "user" ? "justify-end" : "justify-start"}`}
                >
                  <div
                    className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                      message.type === "user"
                        ? "bg-blue-600 text-white"
                        : "bg-gray-100 text-gray-900"
                    }`}
                  >
                    <p className="text-sm">{message.content}</p>
                    <p
                      className={`text-xs mt-1 ${
                        message.type === "user"
                          ? "text-blue-100"
                          : "text-gray-500"
                      }`}
                    >
                      {message.timestamp}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            {/* File Attachments Display */}
            {attachments.length > 0 && (
              <div className="mb-4 p-3 bg-gray-50 rounded-lg">
                <h4 className="text-sm font-medium text-gray-700 mb-2">
                  Attached Files:
                </h4>
                <div className="space-y-2">
                  {attachments.map((file, index) => (
                    <div
                      key={index}
                      className="flex items-center space-x-2 text-sm text-gray-600"
                    >
                      <FileText className="h-4 w-4" />
                      <span>{file.name}</span>
                      <Badge variant="outline" className="text-xs">
                        {(file.size / 1024).toFixed(1)} KB
                      </Badge>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Input Area */}
            <div className="space-y-4">
              <div className="relative">
                <Textarea
                  placeholder="Describe your feature or ask about compliance requirements..."
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyPress={(e) =>
                    e.key === "Enter" && !e.shiftKey && handleSendMessage()
                  }
                  className="min-h-[100px] pr-12 resize-none"
                />
                <div className="absolute bottom-3 right-3 flex space-x-2">
                  <Button
                    variant="ghost"
                    size="icon"
                    className="h-8 w-8"
                    onClick={() =>
                      document.getElementById("file-upload")?.click()
                    }
                    disabled={loading}
                  >
                    <Paperclip className="h-4 w-4" />
                  </Button>
                  <Button
                    size="icon"
                    className="h-8 w-8 bg-blue-600 hover:bg-blue-700"
                    onClick={handleSendMessage}
                    disabled={loading}
                  >
                    <Send className="h-4 w-4" />
                  </Button>
                </div>
              </div>

              {/* Hidden file input */}
              <input
                id="file-upload"
                type="file"
                multiple
                accept=".pdf,.docx,.txt,.md"
                onChange={handleFileUpload}
                className="hidden"
              />

              {/* Tip */}
              <div className="text-sm text-gray-600 bg-blue-50 p-3 rounded-lg">
                <strong>Tip:</strong> Share PRDs, TRDs, and feature
                specifications for better analysis.
              </div>

              {/* Suggested Questions */}
              <div className="bg-blue-50 rounded-lg p-4">
                <h4 className="text-sm font-medium text-blue-900 mb-3">
                  Suggested Questions:
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {suggestedQuestions.map((question, index) => (
                    <Button
                      key={index}
                      variant="outline"
                      size="sm"
                      className="text-left justify-start h-auto py-2 px-3 text-xs"
                      onClick={() => handleSuggestedQuestion(question)}
                    >
                      {question}
                    </Button>
                  ))}
                </div>
              </div>

              {/* Send Instructions */}
              <div className="text-center text-sm text-gray-500">
                Press Enter to send
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
