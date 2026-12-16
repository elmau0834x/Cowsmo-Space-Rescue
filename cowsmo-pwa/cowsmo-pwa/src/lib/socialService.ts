import axios from "axios";
import { api, getApiError } from "./api";

export type CommunityZone = "green" | "blue";
export type CommunityLanguage = "Español" | "English";
export type SocialPostPrivacy = "public" | "private";

export interface SocialPreferences {
  zone: CommunityZone;
  country: string;
  region: string;
  language: CommunityLanguage;
}

export interface SocialPreferencesDraft {
  zone: CommunityZone;
  country: string;
  region: string;
  language: string;
}

export interface SocialComment {
  id: string;
  postId?: string;
  parentCommentId?: string | null;
  authorId?: string;
  avatarUrl?: string | null;
  author: string;
  text: string;
  createdAt?: string;
  moderationCensored?: boolean;
  replies?: SocialComment[];
}

export interface SocialProfilePreview {
  user_id: string;
  username: string;
  display_name: string;
  biography?: string;
  avatar_url?: string | null;
  society_points: number;
  equipped_frame?: string;
  featured_badges: Array<{ id: string; name: string; description: string; icon: string }>;
}

export interface SocialPost {
  id: string;
  privacy?: SocialPostPrivacy;
  authorId?: string;
  likedByUser?: boolean;
  zone: CommunityZone;
  author: string;
  avatar: string;
  avatarUrl?: string | null;
  country: string;
  region: string;
  language: "Español" | "English";
  createdAt: string;
  category: string;
  content: string;
  media: string;
  mediaUrl?: string | null;
  likes: number;
  commentsCount?: number;
  comments: SocialComment[];
  source: "api" | "demo";
  moderationCensored?: boolean;
}

export interface SocialFeedResult {
  posts: SocialPost[];
  source: "api" | "demo";
  warning?: string;
}

interface ApiSocialPost {
  id: string;
  privacy: SocialPostPrivacy;
  author_id?: string | null;
  liked_by_user?: boolean;
  zone: CommunityZone;
  author: string;
  avatar_url?: string | null;
  country: string;
  region: string;
  language: "Español" | "English";
  created_at: string;
  category: string;
  content: string;
  media_url?: string | null;
  likes_count: number;
  comments_count: number;
  moderation_censored?: boolean;
}

interface ApiList<T> {
  items: T[];
}

interface ApiSocialComment {
  id: string;
  post_id: string;
  parent_comment_id?: string | null;
  author_id: string;
  author: string;
  avatar_url?: string | null;
  text: string;
  created_at: string;
  moderation_censored?: boolean;
}

const SOCIAL_PREFERENCES_KEY = "cowsmo.social.preferences";
const communityLanguages: CommunityLanguage[] = ["Español", "English"];

function preferencesKey(userId: string): string {
  return `${SOCIAL_PREFERENCES_KEY}.${encodeURIComponent(userId)}`;
}

function mapApiPost(post: ApiSocialPost): SocialPost {
  return {
    id: post.id,
    privacy: post.privacy,
    authorId: post.author_id ?? undefined,
    likedByUser: post.liked_by_user ?? false,
    zone: post.zone,
    author: post.author,
    avatar: post.zone === "green" ? "🌿" : "🪐",
    avatarUrl: post.avatar_url,
    country: post.country,
    region: post.region,
    language: post.language,
    createdAt: post.created_at,
    category: post.category,
    content: post.content,
    media: post.category,
    mediaUrl: post.media_url,
    likes: post.likes_count,
    commentsCount: post.comments_count,
    comments: [],
    source: "api",
    moderationCensored: post.moderation_censored,
  };
}

export function getSocialPreferences(userId: string): SocialPreferences | null {
  if (!userId) return null;
  const saved = localStorage.getItem(preferencesKey(userId));
  if (!saved) return null;

  try {
    const value: unknown = JSON.parse(saved);
    if (!value || typeof value !== "object") return null;
    const preferences = value as Partial<SocialPreferences>;
    if (
      (preferences.zone !== "green" && preferences.zone !== "blue") ||
      typeof preferences.country !== "string" ||
      !preferences.country.trim() ||
      typeof preferences.region !== "string" ||
      !preferences.region.trim() ||
      !communityLanguages.includes(preferences.language as CommunityLanguage)
    ) return null;

    return {
      zone: preferences.zone,
      country: preferences.country.trim(),
      region: preferences.region.trim(),
      language: preferences.language as CommunityLanguage,
    };
  } catch {
    return null;
  }
}

export function saveSocialPreferences(userId: string, draft: SocialPreferencesDraft): SocialPreferences {
  if (!userId) throw new Error("Inicia sesión para guardar las preferencias de Social.");
  const country = draft.country.trim();
  const region = draft.region.trim();
  if (!country || !region || !communityLanguages.includes(draft.language as CommunityLanguage)) {
    throw new Error("Completa país, región e idioma para guardar la configuración de Social.");
  }

  const preferences: SocialPreferences = {
    zone: draft.zone,
    country,
    region,
    language: draft.language as CommunityLanguage,
  };
  localStorage.setItem(preferencesKey(userId), JSON.stringify(preferences));
  return preferences;
}

const demoPosts: SocialPost[] = [
  {
    id: "demo-green-1",
    zone: "green",
    author: "Semilla Viajera",
    avatar: "🌱",
    country: "México",
    region: "Yucatán",
    language: "Español",
    createdAt: "2026-11-10T12:00:00Z",
    category: "Conservación",
    content: "En nuestra actividad de hoy dibujamos los polinizadores que visitan el jardín y aprendimos por qué las flores nativas les ayudan.",
    media: "Jardín de polinizadores",
    likes: 18,
    comments: [{ id: "demo-comment-1", author: "Club Hoja", text: "¡Qué buena idea para observar la naturaleza!" }],
    source: "demo",
  },
  {
    id: "demo-green-2",
    zone: "green",
    author: "Club Hoja",
    avatar: "🍃",
    country: "Colombia",
    region: "Antioquia",
    language: "Español",
    createdAt: "2026-11-08T15:30:00Z",
    category: "Reutilización",
    content: "Convertimos cajas limpias en organizadores para semillas. Antes de reutilizar, revisamos que el material estuviera seco y seguro.",
    media: "Taller de cartón reutilizado",
    likes: 12,
    comments: [],
    source: "demo",
  },
  {
    id: "demo-blue-1",
    zone: "blue",
    author: "Órbita Azul",
    avatar: "🪐",
    country: "México",
    region: "Jalisco",
    language: "Español",
    createdAt: "2026-11-11T09:45:00Z",
    category: "Niveles y desafíos",
    content: "¿Qué ruta usarían para llegar a la siguiente plataforma sin perder las estrellas? Estoy practicando saltos cortos y observando el patrón.",
    media: "Desafío de plataformas",
    likes: 24,
    comments: [{ id: "demo-comment-2", author: "Cometa Curioso", text: "¡Probaría primero por la plataforma de abajo!" }],
    source: "demo",
  },
  {
    id: "demo-blue-2",
    zone: "blue",
    author: "Cometa Curioso",
    avatar: "🚀",
    country: "Chile",
    region: "Valparaíso",
    language: "English",
    createdAt: "2026-11-06T18:20:00Z",
    category: "Experiencias de juego",
    content: "My favorite part is exploring at my own pace. I like looking for small details before moving to the next challenge.",
    media: "Partida de Cowsmo",
    likes: 9,
    comments: [],
    source: "demo",
  },
];

export const socialService = {
  async createPost(data: {
    zone: CommunityZone;
    privacy: SocialPostPrivacy;
    country: string;
    region: string;
    language: CommunityLanguage;
    category: string;
    content: string;
    media_url?: string | null;
    media_base64?: string | null;
  }): Promise<{ society_points: number; moderation_censored: boolean; moderation_message: string }> {
    const response = await api.post("/social/posts", {
      ...data,
      status: "published",
    });
    return response.data;
  },
  async updatePost(id: string, data: {
    zone: CommunityZone;
    privacy: SocialPostPrivacy;
    country: string;
    region: string;
    language: CommunityLanguage;
    category: string;
    content: string;
    media_url?: string | null;
    media_base64?: string | null;
    status?: "draft" | "published" | "hidden";
  }): Promise<SocialPost> {
    const response = await api.patch<ApiSocialPost>(`/social/posts/${encodeURIComponent(id)}`, data);
    return mapApiPost(response.data);
  },
  async getPosts(filters?: { country?: string; region?: string; language?: CommunityLanguage }): Promise<SocialFeedResult> {
    try {
      const response = await api.get<ApiList<ApiSocialPost>>("/social/posts", {
        params: {
          country: filters?.country || undefined,
          region: filters?.region || undefined,
          language: filters?.language || undefined,
        },
      });
      return {
        source: "api",
        posts: response.data.items.map(mapApiPost),
      };
    } catch (error) {
      if (!axios.isAxiosError(error) || (error.response && error.response.status !== 404)) throw error;
      return {
        source: "demo",
        posts: demoPosts
          .filter((post) =>
            (!filters?.country || post.country === filters.country) &&
            (!filters?.language || post.language === filters.language)
          )
          .sort((left, right) => {
            const leftRegionPriority = left.region === filters?.region ? 0 : 1;
            const rightRegionPriority = right.region === filters?.region ? 0 : 1;
            return leftRegionPriority - rightRegionPriority ||
              Date.parse(right.createdAt) - Date.parse(left.createdAt);
          })
          .map((post) => ({
            ...post,
            comments: post.comments.map((comment) => ({ ...comment })),
          })),
        warning: getApiError(error),
      };
    }
  },
  async getActivity(section: "posts" | "likes" | "favorites"): Promise<SocialPost[]> {
    const response = await api.get<ApiList<ApiSocialPost>>("/profiles/me/social-activity", { params: { section } });
    return response.data.items.map(mapApiPost);
  },
  async likePost(id: string): Promise<void> {
    await api.post(`/social/posts/${encodeURIComponent(id)}/like`);
  },
  async unlikePost(id: string): Promise<void> {
    await api.delete(`/social/posts/${encodeURIComponent(id)}/like`);
  },
  async favoritePost(id: string): Promise<void> {
    await api.post("/favorites", { target_type: "post", target_id: id });
  },
  async hidePost(id: string, scope: "post" | "author"): Promise<void> {
    await api.post(`/social/posts/${encodeURIComponent(id)}/hide`, { scope });
  },
  async reportPost(id: string, target: "post" | "profile", reason: string): Promise<void> {
    await api.post(`/social/posts/${encodeURIComponent(id)}/report`, { target, reason });
  },
  async getComments(id: string): Promise<{ comments: SocialComment[]; total: number }> {
    const response = await api.get<ApiList<ApiSocialComment> & { total: number }>(`/social/posts/${encodeURIComponent(id)}/comments`);
    const comments = response.data.items.map((comment) => ({
      id: comment.id,
      postId: comment.post_id,
      parentCommentId: comment.parent_comment_id,
      authorId: comment.author_id,
      avatarUrl: comment.avatar_url,
      author: comment.author,
      text: comment.text,
      createdAt: comment.created_at,
      moderationCensored: comment.moderation_censored,
    }));
    return { comments, total: response.data.total };
  },
  async createComment(
    id: string,
    text: string,
    parentCommentId?: string,
  ): Promise<{ moderation_censored: boolean; moderation_message: string; society_points: number }> {
    const response = await api.post(`/social/posts/${encodeURIComponent(id)}/comments`, {
      text,
      parent_comment_id: parentCommentId || null,
    });
    return response.data;
  },
  async getProfilePreview(id: string): Promise<SocialProfilePreview> {
    const response = await api.get<SocialProfilePreview>(`/profiles/${encodeURIComponent(id)}/preview`);
    return response.data;
  },
};
