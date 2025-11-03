import { Outlet, Navigate, useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";
import SystemLoading from "./Loading/SystemLoading";

function ProtectedRoute({ roles }) {
  const navigate = useNavigate();
  const { user, hasAuth, loading, initialized, isAdmin, isOperator } = useAuth();

  // Wait for auth to initialize
  if (!initialized || loading) {
    return <SystemLoading />;
  }

  // If not authenticated, redirect to login
  if (!hasAuth) {
    return <Navigate to="/login" replace />;
  }

  // Get user role - map the context roles to expected format
  let userRole = "";
  if (isAdmin) {
    userRole = "admin";
  } else if (isOperator) {
    userRole = "operator";
  }

  // Check if user has required role
  const hasRequiredRole = roles.includes(userRole);

  // Redirect back if authenticated but not authorized
  useEffect(() => {
    if (hasAuth && !hasRequiredRole) {
      navigate(-1);
    }
  }, [hasAuth, hasRequiredRole, navigate]);

  // If user doesn't have required role, return null (will redirect via useEffect)
  if (!hasRequiredRole) {
    return null;
  }

  return <Outlet />;
}

export default ProtectedRoute;
