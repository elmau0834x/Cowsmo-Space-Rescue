export type Role = "user" | "admin";
export interface User {
  id: string;
  email: string;
  role: Role;
  status?: string;
}
export interface Profile {
  user_id: string;
  username: string;
  display_name: string;
  biography?: string;
  avatar_url?: string | null;
  society_points?: number;
  equipped_frame?: string;
  featured_badges?: string[];
  profile_frames?: ProfileFrame[];
  unlocked_badges?: ProfileBadge[];
  preferences?: {
    language?: "es" | "en";
    theme?: "light" | "dark" | "system";
    notifications_enabled?: boolean;
  };
  social_preferences?: {
    zone?: "green" | "blue";
    country?: string;
    region?: string;
    language?: "Español" | "English" | "";
    blocked_users?: string[];
    interaction_notifications?: boolean;
    publication_privacy?: "public" | "followers" | "private";
    content_filter?: "strict" | "standard" | "minimal";
  };
}
export interface ProfileFrame {
  id: string;
  name: string;
  description: string;
}
export interface ProfileBadge {
  id: string;
  name: string;
  description: string;
  icon: string;
  unlocked_at?: string | null;
}
export interface ApiList<T> {
  items: T[];
  total?: number;
}
export interface Progress {
  user_id?: string;
  game_id?: string;
  current_world_id?: string | null;
  current_level_id?: string | null;
  completed_levels: string[];
  completed_secret_objectives?: string[];
  total_play_time_seconds?: number;
  version: number;
}
export interface WikiArticle {
  id?: string;
  title: string;
  slug: string;
  category?: string;
  content?: string;
  updated_at?: string;
  details?: WikiDetails | null;
}
export interface WikiDetails {
  record_code?: string | null;
  editorial_note?: string | null;
  subtitle?: string | null;
  description?: string | null;
  image_url?: string | null;
  gallery?: string[];
  type?: string | null;
  location?: string | null;
  related_elements?: string | null;
  entry_status?: string | null;
  characteristics?: string | null;
  inhabitants?: string | null;
  environmental_conditions?: string | null;
  natural_resources?: string | null;
  species?: string | null;
  story_role?: string | null;
  personality?: string | null;
  abilities?: string | null;
  equipment?: string | null;
  background?: string | null;
  relationships?: string | null;
  requirement?: string | null;
  unlock_conditions?: string | null;
  related_level?: string | null;
  rarity?: string | null;
  obtained_at?: string | null;
  number?: string | null;
  primary_objective?: string | null;
  secondary_objectives?: string | null;
  characters?: string | null;
  enemies?: string | null;
  mechanics?: string | null;
  tools?: string | null;
  collectibles?: string | null;
  rewards?: string | null;
  badges?: string | null;
  zones?: string | null;
  related_levels?: string | null;
  points_of_interest?: string | null;
  resources?: string | null;
  legend?: string | null;
  act_number?: string | null;
  full_story?: string | null;
  key_events?: string | null;
  related_chapters?: string | null;
}
export interface NotificationItem {
  id?: string;
  title?: string;
  message?: string;
  body?: string;
  read?: boolean;
  created_at?: string;
}
