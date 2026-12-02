import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideRouter } from '@angular/router';
import { routes } from './app.routes';
import { provideHttpClient } from '@angular/common/http';

// The appConfig object is an ApplicationConfig that provides global error listeners, router configuration, and HTTP client configuration for the Angular application.
// It is used to set up the necessary providers for the application to function correctly.

export const appConfig: ApplicationConfig = {
    providers: [
        provideBrowserGlobalErrorListeners(),
        provideRouter(routes),
        provideHttpClient()
    ]
};