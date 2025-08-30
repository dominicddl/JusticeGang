
import { createClient } from '@supabase/supabase-js'

// Replace with your Supabase project URL + anon key
const supabaseUrl = "https://hidxcmywnoxzewfkwioy.supabase.co"
const supabaseAnonKey = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImhpZHhjbXl3bm94emV3Zmt3aW95Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTY0ODk0MzksImV4cCI6MjA3MjA2NTQzOX0.anioilGuK5EBHBWo05D_Y0Cc4l_9svKp9pX2DkfhroE"

export const supabase = createClient(supabaseUrl, supabaseAnonKey)

// 🔹 Sign up a new user
async function signUp(email, password) {
  const { data, error } = await supabase.auth.signUp({
    email,
    password,
  })

  if (error) {
    console.error("Signup failed:", error.message)
  } else {
    console.log("Signup success:", data)
  }
}

// 🔹 Log in an existing user
async function login(email, password) {
  const { data, error } = await supabase.auth.signInWithPassword({
    email,
    password,
  })

  if (error) {
    console.error("Login failed:", error.message)
  } else {
    console.log("Login success:", data)
  }
}

