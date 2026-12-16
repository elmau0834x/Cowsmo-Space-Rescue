import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { RealtimeProvider } from "./context/RealtimeContext";
import Layout from "./components/Layout";
import { PublicPagesLayout } from "./components/PublicPagesLayout";
import { GuestOnly, RequireAuth, RequireRole } from "./components/RouteGuards";
import { LoginPage, RegisterPage, RecoveryPage, LockPage, UnlockPage, VerifyEmailPage, ResendVerificationPage, ResetPasswordPage } from "./pages/AuthPages";
import { AboutSoftwarePage, AboutTeamPage } from "./pages/InfoPages";
import { SocialPage } from "./pages/SocialPage";
import { AdminSocialPage } from "./pages/AdminSocialPage";
import { AdminConductLogPage } from "./pages/AdminConductLogPage";
import { AdminReportsPage } from "./pages/AdminReportsPage";
import { ActivityCenterPage } from "./pages/ActivityCenterPage";
import {
  HomePage, ProfilePage, ProgressPage, AchievementsPage, WikiPage, WikiArticlePage,
  SettingsPage, FavoritesPage, DetailPage, AdminPage
} from "./pages/AppPages";

function SplashRedirect() {
  return <Navigate to="/login" replace/>;
}
export default function App() {
  return <BrowserRouter><AuthProvider><RealtimeProvider><Routes>
    <Route path="/" element={<SplashRedirect/>}/>
    <Route element={<GuestOnly/>}>
      <Route path="/login" element={<LoginPage/>}/>
      <Route path="/register" element={<RegisterPage/>}/>
      <Route path="/recovery" element={<RecoveryPage/>}/>
      <Route path="/verify-email/resend" element={<ResendVerificationPage/>}/>
      <Route path="/lock-account" element={<LockPage/>}/>
      <Route path="/unlock-account" element={<UnlockPage/>}/>
    </Route>
    <Route path="/verify-email" element={<VerifyEmailPage/>}/>
    <Route path="/reset-password" element={<ResetPasswordPage/>}/>
    <Route element={<PublicPagesLayout/>}>
      <Route path="/wiki" element={<WikiPage/>}/>
      <Route path="/wiki/:slug" element={<WikiArticlePage/>}/>
      <Route path="/about-software" element={<AboutSoftwarePage/>}/>
      <Route path="/about-team" element={<AboutTeamPage/>}/>
    </Route>
    <Route element={<RequireAuth/>}>
      <Route element={<Layout/>}>
        <Route path="/profile" element={<ProfilePage/>}/>
        <Route path="/settings" element={<SettingsPage/>}/>
        <Route path="/activity" element={<ActivityCenterPage/>}/>
        <Route path="/notifications" element={<Navigate to="/activity" replace/>}/>
        <Route element={<RequireRole role="user" redirectTo="/admin"/>}>
          <Route path="/home" element={<HomePage/>}/>
          <Route path="/social" element={<SocialPage/>}/>
          <Route path="/progress" element={<ProgressPage/>}/>
          <Route path="/rankings" element={<Navigate to="/progress" replace/>}/>
          <Route path="/achievements" element={<AchievementsPage/>}/>
          <Route path="/favorites" element={<FavoritesPage/>}/>
          <Route path="/detail" element={<DetailPage/>}/>
        </Route>
        <Route element={<RequireRole role="admin" redirectTo="/home"/>}>
          <Route path="/admin" element={<AdminPage/>}/>
          <Route path="/admin/social" element={<AdminSocialPage/>}/>
          <Route path="/admin/conduct" element={<AdminConductLogPage/>}/>
          <Route path="/admin/reports" element={<AdminReportsPage/>}/>
        </Route>
      </Route>
    </Route>
    <Route path="*" element={<Navigate to="/" replace/>}/>
  </Routes></RealtimeProvider></AuthProvider></BrowserRouter>;
}
