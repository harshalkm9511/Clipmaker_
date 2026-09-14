import axios from 'axios';
import { 
  LoginInput, 
  Project, 
  ProjectInput, 
  RegisterInput, 
  TokenResponse, 
  UploadResponse, 
  User, 
  ProcessingJob,
  Clip
} from "@/types/api";

const AUTH_TOKEN_KEY = "token";
const AUTH_EVENT = "auth-token-change";

function normalizeApiUrl() {
  const isServer = typeof window === "undefined";
  // On server (Docker), we use the service name 'backend'
  // On client (Browser), we use 'localhost'
  const host = isServer ? "http://backend:8000" : "http://localhost:8000";
  const rawUrl = process.env.NEXT_PUBLIC_API_URL || host;
  
  const cleaned = rawUrl.replace(/\/$/, "");
  return cleaned.endsWith("/api") ? cleaned : `${cleaned}/api`;
}

export const API_URL = normalizeApiUrl();

export const api = axios.create({
  baseURL: API_URL,
});

const wait = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

export function buildApiUrl(path: string) {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_URL}${normalizedPath}`;
}

export function getClipPlaybackUrl(clipId: string) {
  return buildApiUrl(`/videos/download/${clipId}`);
}

// Auth Helpers
export const getAuthToken = () => {
  if (typeof window !== "undefined") {
    return localStorage.getItem(AUTH_TOKEN_KEY);
  }
  return null;
};

function emitAuthTokenChange() {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event(AUTH_EVENT));
  }
}

export const setAuthToken = (token: string) => {
  if (typeof window !== "undefined") {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
    emitAuthTokenChange();
  }
};

export const removeAuthToken = () => {
  if (typeof window !== "undefined") {
    localStorage.removeItem(AUTH_TOKEN_KEY);
    emitAuthTokenChange();
  }
};

export function subscribeToAuthToken(callback: () => void) {
  if (typeof window === "undefined") {
    return () => undefined;
  }

  const handler = () => callback();
  window.addEventListener("storage", handler);
  window.addEventListener(AUTH_EVENT, handler);

  return () => {
    window.removeEventListener("storage", handler);
    window.removeEventListener(AUTH_EVENT, handler);
  };
}

api.interceptors.request.use(
  (config) => {
    const token = getAuthToken();
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      removeAuthToken();
      if (typeof window !== "undefined") {
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

// --- MOCK API FUNCTIONS ---

export async function loginRequest(input: LoginInput): Promise<TokenResponse> {
  const formData = new FormData();
  formData.append("username", input.email);
  formData.append("password", input.password);
  
  const response = await api.post("/auth/login", formData);
  return response.data;
}

export async function registerRequest(input: RegisterInput): Promise<User> {
  const response = await api.post("/auth/register", {
    email: input.email,
    password: input.password
  });
  return response.data;
}

export async function fetchCurrentUser(): Promise<User> {
  const response = await api.get("/auth/me");
  return response.data;
}

export async function fetchProjects(): Promise<Project[]> {
  const response = await api.get("/projects/");
  return response.data;
}

export async function fetchProject(projectId: string): Promise<Project> {
  const response = await api.get(`/projects/${projectId}`);
  return response.data;
}

export async function createProject(input: ProjectInput): Promise<Project> {
  const response = await api.post("/projects/", input);
  return response.data;
}

export async function uploadVideo(formData: FormData): Promise<UploadResponse> {
  const response = await api.post("/videos/upload", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return response.data;
}

export async function fetchJob(jobId: string): Promise<ProcessingJob> {
  const response = await api.get(`/videos/jobs/${jobId}`);
  return response.data;
}

export async function fetchClips(projectId?: string): Promise<Clip[]> {
  const params = projectId ? { project_id: projectId } : {};
  const response = await api.get("/videos/clips", { params });
  return response.data;
}

export async function updateClip(_clipId: string, _updates: Partial<Clip>): Promise<Clip> {
  void _clipId;
  void _updates;
  await wait(500);
  return {} as Clip;
}

export async function deleteProject(_projectId: string): Promise<void> {
  await api.delete(`/projects/${_projectId}`);
}

export async function deleteClip(clipId: string): Promise<void> {
  await api.delete(`/videos/clips/${clipId}`);
}
