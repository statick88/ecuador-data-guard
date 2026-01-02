/**
 * Jest Setup File for Ecuador Data Guard Frontend.
 *
 * Configures the test environment and adds global mocks
 * for testing React components.
 *
 * Author: Ecuador Data Guard Team
 * Version: 1.0.0
 */

// -----------------------------------------------------------------------------
// Extend Jest timeout
// -----------------------------------------------------------------------------
jest.setTimeout(10000);

// -----------------------------------------------------------------------------
// Mock window.matchMedia
// -----------------------------------------------------------------------------
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: jest.fn().mockImplementation((query) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: jest.fn(),
    removeListener: jest.fn(),
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    dispatchEvent: jest.fn(),
  })),
});

// -----------------------------------------------------------------------------
// Mock window.resizeTo
// -----------------------------------------------------------------------------
window.resizeTo = function resizeTo(width, height) {
  Object.defineProperty(window, 'innerWidth', {
    writable: true,
    configurable: true,
    value: width,
  });
  Object.defineProperty(window, 'innerHeight', {
    writable: true,
    configurable: true,
    value: height,
  });
  window.dispatchEvent(new Event('resize'));
};

// -----------------------------------------------------------------------------
// Mock IntersectionObserver
// -----------------------------------------------------------------------------
class MockIntersectionObserver {
  constructor(callback) {
    this.callback = callback;
  }
  observe() {
    return null;
  }
  unobserve() {
    return null;
  }
  disconnect() {
    return null;
  }
}
Object.defineProperty(window, 'IntersectionObserver', {
  writable: true,
  value: MockIntersectionObserver,
});

// -----------------------------------------------------------------------------
// Mock ResizeObserver
// -----------------------------------------------------------------------------
class MockResizeObserver {
  constructor(callback) {
    this.callback = callback;
  }
  observe() {
    return null;
  }
  unobserve() {
    return null;
  }
  disconnect() {
    return null;
  }
}
Object.defineProperty(window, 'ResizeObserver', {
  writable: true,
  value: MockResizeObserver,
});

// -----------------------------------------------------------------------------
// Mock scrollTo
// -----------------------------------------------------------------------------
window.scrollTo = jest.fn();

// -----------------------------------------------------------------------------
// Mock console for cleaner test output (optional)
// -----------------------------------------------------------------------------
// Uncomment to silence console during tests
// global.console = {
//   ...console,
//   log: jest.fn(),
//   debug: jest.fn(),
//   info: jest.fn(),
//   warn: jest.fn(),
//   error: jest.fn(),
// };

// -----------------------------------------------------------------------------
// Mock next/navigation
// -----------------------------------------------------------------------------
jest.mock('next/navigation', () => ({
  useRouter() {
    return {
      push: jest.fn(),
      replace: jest.fn(),
      prefetch: jest.fn(),
      back: jest.fn(),
    };
  },
  usePathname() {
    return '/';
  },
  useSearchParams() {
    return new URLSearchParams();
  },
}));

// -----------------------------------------------------------------------------
// Mock next/image
// -----------------------------------------------------------------------------
jest.mock('next/image', () => ({
  __esModule: true,
  default(props: React.SVGProps<SVGSVGElement>) {
    return <svg {...props} />;
  },
}));

// -----------------------------------------------------------------------------
// Mock axios
// -----------------------------------------------------------------------------
jest.mock('axios', () => ({
  create: jest.fn(() => ({
    get: jest.fn(),
    post: jest.fn(),
    put: jest.fn(),
    delete: jest.fn(),
    interceptors: {
      request: { use: jest.fn(), eject: jest.fn() },
      response: { use: jest.fn(), eject: jest.fn() },
    },
  })),
  get: jest.fn(),
  post: jest.fn(),
  put: jest.fn(),
  delete: jest.fn(),
  patch: jest.fn(),
}));

// -----------------------------------------------------------------------------
// Mockzustand stores
// -----------------------------------------------------------------------------
jest.mock('@/store/authStore', () => ({
  useAuthStore: jest.fn((selector) => {
    const state = {
      user: {
        id: 'test-user-123',
        email: 'test@empresa.com',
        role: 'EMPRESA_ADMIN',
        company_id: 'company-test-123',
      },
      accessToken: 'test-token',
      isAuthenticated: true,
      isLoading: false,
      login: jest.fn(),
      logout: jest.fn(),
      checkAuth: jest.fn(),
      setUser: jest.fn(),
    };
    return selector ? selector(state) : state;
  }),
}));

jest.mock('@/store/notificationStore', () => ({
  useNotificationStore: jest.fn((selector) => {
    const state = {
      notifications: [],
      unreadCount: 0,
      fetchNotifications: jest.fn(),
      markAsRead: jest.fn(),
      markAllAsRead: jest.fn(),
    };
    return selector ? selector(state) : state;
  }),
}));

jest.mock('@/store/uiStore', () => ({
  useUIStore: jest.fn((selector) => {
    const state = {
      sidebarOpen: true,
      theme: 'light',
      toggleSidebar: jest.fn(),
      setTheme: jest.fn(),
    };
    return selector ? selector(state) : state;
  }),
}));

// -----------------------------------------------------------------------------
// Mock localStorage and sessionStorage
// -----------------------------------------------------------------------------
const localStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
};

const sessionStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
};

Object.defineProperty(global, 'localStorage', {
  value: localStorageMock,
});

Object.defineProperty(global, 'sessionStorage', {
  value: sessionStorageMock,
});

// -----------------------------------------------------------------------------
// Cleanup after each test
// -----------------------------------------------------------------------------
afterEach(() => {
  // Clear all mocks
  jest.clearAllMocks();

  // Reset any mocked router state
  localStorageMock.getItem.mockReturnValue(null);
  localStorageMock.setItem.mockReturnValue(undefined);
  localStorageMock.removeItem.mockReturnValue(undefined);
});

// -----------------------------------------------------------------------------
// Suppress specific console warnings during tests
// -----------------------------------------------------------------------------
const originalWarn = console.warn;
const originalError = console.error;

beforeAll(() => {
  console.warn = (...args) => {
    // Suppress specific warnings
    if (
      typeof args[0] === 'string' &&
      (args[0].includes('React Router') ||
        args[0].includes('useLayoutEffect') ||
        args[0].includes('act()'))
    ) {
      return;
    }
    originalWarn.call(console, ...args);
  };

  console.error = (...args) => {
    // Suppress specific errors
    if (
      typeof args[0] === 'string' &&
      (args[0].includes('Warning: An update to') ||
        args[0].includes('act()'))
    ) {
      return;
    }
    originalError.call(console, ...args);
  };
});

afterAll(() => {
  console.warn = originalWarn;
  console.error = originalError;
});
