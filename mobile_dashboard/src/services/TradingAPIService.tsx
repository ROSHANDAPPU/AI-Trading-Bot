import axios, {AxiosResponse} from 'axios';

const API_BASE_URL = 'http://localhost:3001';

export class TradingAPIService {
  private static instance: TradingAPIService;
  private baseURL: string;

  constructor() {
    this.baseURL = API_BASE_URL;
  }

  static getInstance(): TradingAPIService {
    if (!TradingAPIService.instance) {
      TradingAPIService.instance = new TradingAPIService();
    }
    return TradingAPIService.instance;
  }

  private async request<T>(endpoint: string, options?: any): Promise<T> {
    try {
      const response: AxiosResponse<T> = await axios({
        url: `${this.baseURL}${endpoint}`,
        timeout: 10000,
        ...options,
      });
      return response.data;
    } catch (error) {
      console.error(`API Error: ${endpoint}`, error);
      throw error;
    }
  }

  // Dashboard Data
  static async getDashboardData() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/dashboard');
  }

  // Account Information
  static async getAccountInfo() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/account');
  }

  // Portfolio Data
  static async getPortfolioData() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/portfolio');
  }

  // Trading History
  static async getTradingHistory(limit: number = 50) {
    const instance = TradingAPIService.getInstance();
    return instance.request(`/api/trades?limit=${limit}`);
  }

  // AI Predictions
  static async getAIPredictions() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/ai/predictions');
  }

  // Market Data
  static async getMarketData(symbol: string) {
    const instance = TradingAPIService.getInstance();
    return instance.request(`/api/market/${symbol}`);
  }

  // Open Positions
  static async getOpenPositions() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/positions');
  }

  // Close Position
  static async closePosition(positionId: string) {
    const instance = TradingAPIService.getInstance();
    return instance.request(`/api/positions/${positionId}/close`, {
      method: 'POST',
    });
  }

  // System Status
  static async getSystemStatus() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/status');
  }

  // Performance Metrics
  static async getPerformanceMetrics(period: string = '30d') {
    const instance = TradingAPIService.getInstance();
    return instance.request(`/api/performance?period=${period}`);
  }

  // Risk Metrics
  static async getRiskMetrics() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/risk');
  }

  // Settings
  static async getSettings() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/settings');
  }

  static async updateSettings(settings: any) {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/settings', {
      method: 'PUT',
      data: settings,
    });
  }

  // Notifications
  static async getNotifications() {
    const instance = TradingAPIService.getInstance();
    return instance.request('/api/notifications');
  }

  static async markNotificationRead(notificationId: string) {
    const instance = TradingAPIService.getInstance();
    return instance.request(`/api/notifications/${notificationId}/read`, {
      method: 'POST',
    });
  }
}

export default TradingAPIService;