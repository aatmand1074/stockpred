"use client";
import { Component, type ReactNode } from "react";

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
  symbol?: string;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false, error: null };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  handleRetry = () => {
    this.setState({ hasError: false, error: null });
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) return this.props.fallback;
      return (
        <div className="bg-surface border border-border rounded-lg p-6 text-center">
          <p className="text-sm text-muted mb-1">Something went wrong</p>
          {this.state.error && (
            <p className="text-xs text-muted font-mono mb-4 opacity-60">{this.state.error.message}</p>
          )}
          <button
            onClick={this.handleRetry}
            className="px-3 py-1.5 text-xs bg-accent text-black rounded font-semibold hover:opacity-90 transition-opacity"
          >
            Retry
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
