/**
 * E2E Tests for Authentication Flow.
 *
 * Tests the complete authentication flow including
 * login, registration, and protected routes.
 *
 * Author: Ecuador Data Guard Team
 * Version: 1.0.0
 */

import { test, expect } from '@playwright/test';

test.describe('Authentication Flow', () => {
  // -----------------------------------------------------------------------------
  // Login Page Tests
  // -----------------------------------------------------------------------------
  test.describe('Login Page', () => {
    test.beforeEach(async ({ page }) => {
      await page.goto('/auth/login');
    });

    test('should display login form', async ({ page }) => {
      await expect(page.locator('h1')).toContainText('Iniciar Sesión');
      await expect(page.locator('input[type="email"]')).toBeVisible();
      await expect(page.locator('input[type="password"]')).toBeVisible();
      await expect(page.locator('button[type="submit"]')).toBeVisible();
    });

    test('should show validation errors for empty fields', async ({ page }) => {
      await page.locator('button[type="submit"]').click();

      await expect(page.locator('text=El email es requerido')).toBeVisible();
      await expect(page.locator('text=La contraseña es requerida')).toBeVisible();
    });

    test('should show error for invalid email format', async ({ page }) => {
      await page.locator('input[type="email"]').fill('invalid-email');
      await page.locator('input[type="password"]').fill('password123');
      await page.locator('button[type="submit"]').click();

      await expect(page.locator('text=Email inválido')).toBeVisible();
    });

    test('should navigate to register page', async ({ page }) => {
      await page.locator('text=¿No tienes una cuenta?').click();
      await expect(page).toHaveURL('/auth/register');
    });

    test('should navigate to forgot password page', async ({ page }) => {
      await page.locator('text=¿Olvidaste tu contraseña?').click();
      await expect(page).toHaveURL('/auth/forgot-password');
    });
  });

  // -----------------------------------------------------------------------------
  // Login Functionality Tests
  // -----------------------------------------------------------------------------
  test.describe('Login Functionality', () => {
    test('should login successfully with valid credentials', async ({ page }) => {
      await page.goto('/auth/login');

      // Mock API response
      await page.route('/api/auth/login', async (route) => {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            success: true,
            access_token: 'mock-token',
            refresh_token: 'mock-refresh-token',
            token_type: 'bearer',
            user: {
              id: 'user-123',
              email: 'test@empresa.com',
              role: 'EMPRESA_ADMIN',
            },
          }),
        });
      });

      await page.locator('input[type="email"]').fill('test@empresa.com');
      await page.locator('input[type="password"]').fill('securepassword123');
      await page.locator('button[type="submit"]').click();

      // Should redirect to dashboard
      await expect(page).toHaveURL('/dashboard');
    });

    test('should show error for invalid credentials', async ({ page }) => {
      await page.goto('/auth/login');

      await page.route('/api/auth/login', async (route) => {
        await route.fulfill({
          status: 401,
          contentType: 'application/json',
          body: JSON.stringify({
            success: false,
            error: 'Credenciales inválidas',
          }),
        });
      });

      await page.locator('input[type="email"]').fill('test@empresa.com');
      await page.locator('input[type="password"]').fill('wrongpassword');
      await page.locator('button[type="submit"]').click();

      await expect(page.locator('text=Credenciales inválidas')).toBeVisible();
    });

    test('should show loading state during login', async ({ page }) => {
      await page.goto('/auth/login');

      // Slow response
      await page.route('/api/auth/login', async (route) => {
        await page.waitForTimeout(2000);
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            success: true,
            access_token: 'mock-token',
          }),
        });
      });

      await page.locator('input[type="email"]').fill('test@empresa.com');
      await page.locator('input[type="password"]').fill('password123');
      await page.locator('button[type="submit"]').click();

      // Should show loading
      await expect(page.locator('button[type="submit"]')).toHaveText(/Cargando.../i);
    });
  });

  // -----------------------------------------------------------------------------
  // Protected Routes Tests
  // -----------------------------------------------------------------------------
  test.describe('Protected Routes', () => {
    test('should redirect to login when accessing dashboard without auth', async ({
      page,
    }) => {
      await page.goto('/dashboard');
      await expect(page).toHaveURL('/auth/login');
    });

    test('should allow access to dashboard when authenticated', async ({ page }) => {
      // Set auth token
      await page.addInitScript(() => {
        localStorage.setItem('accessToken', 'mock-token');
        localStorage.setItem('user', JSON.stringify({
          id: 'user-123',
          email: 'test@empresa.com',
          role: 'EMPRESA_ADMIN',
        }));
      });

      await page.goto('/dashboard');
      await expect(page.locator('h1')).toContainText('Dashboard');
    });

    test('should logout user and redirect to login', async ({ page }) => {
      // Set auth token
      await page.addInitScript(() => {
        localStorage.setItem('accessToken', 'mock-token');
        localStorage.setItem('user', JSON.stringify({
          id: 'user-123',
          email: 'test@empresa.com',
          role: 'EMPRESA_ADMIN',
        }));
      });

      await page.goto('/dashboard');

      // Click logout
      await page.locator('button:has-text("Cerrar sesión")').click();

      // Should redirect to login
      await expect(page).toHaveURL('/auth/login');
      expect(localStorage.getItem('accessToken')).toBeNull();
    });
  });

  // -----------------------------------------------------------------------------
  // Registration Page Tests
  // -----------------------------------------------------------------------------
  test.describe('Registration Page', () => {
    test.beforeEach(async ({ page }) => {
      await page.goto('/auth/register');
    });

    test('should display registration form', async ({ page }) => {
      await expect(page.locator('h1')).toContainText('Registro');
      await expect(page.locator('input[type="email"]')).toBeVisible();
      await expect(page.locator('input[type="password"]')).toBeVisible();
      await expect(page.locator('input[type="company"]')).toBeVisible();
      await expect(page.locator('button[type="submit"]')).toBeVisible();
    });

    test('should validate password strength', async ({ page }) => {
      await page.locator('input[type="password"]').fill('123');

      await expect(page.locator('text=La contraseña debe tener al menos 8 caracteres')).toBeVisible();
    });

    test('should register successfully', async ({ page }) => {
      await page.route('/api/auth/register', async (route) => {
        await route.fulfill({
          status: 201,
          contentType: 'application/json',
          body: JSON.stringify({
            success: true,
            message: 'Usuario registrado exitosamente',
          }),
        });
      });

      await page.locator('input[type="email"]').fill('new@empresa.com');
      await page.locator('input[type="password"]').fill('securepassword123');
      await page.locator('input[name="company_name"]').fill('Nueva Empresa');
      await page.locator('button[type="submit"]').click();

      await expect(page.locator('text=Usuario registrado exitosamente')).toBeVisible();
    });
  });
});
