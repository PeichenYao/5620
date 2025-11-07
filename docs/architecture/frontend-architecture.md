# Frontend Architecture

基于Next.js框架和简化的TypeScript使用，定义前端特定的架构细节：

## Component Architecture

### Component Organization

```
apps/web/src/
├── components/           # UI组件
│   ├── ui/              # 基础UI组件
│   │   ├── Button/
│   │   ├── Input/
│   │   ├── Modal/
│   │   └── Card/
│   ├── layout/          # 布局组件
│   │   ├── Header/
│   │   ├── Sidebar/
│   │   └── Footer/
│   ├── features/        # 功能组件
│   │   ├── Search/
│   │   ├── ProductCard/
│   │   ├── ChatWidget/
│   │   └── RecommendationList/
│   └── pages/           # 页面组件
│       ├── Home/
│       ├── Search/
│       ├── ProductDetail/
│       └── Dashboard/
├── hooks/               # 自定义React Hooks
├── services/            # API客户端服务
├── stores/              # Zustand状态管理
├── styles/              # 全局样式和主题
├── utils/               # 前端工具函数
└── types/               # TypeScript类型定义
```

### Component Template

```typescript
// components/features/Search/SearchInput.tsx
import React, { useState } from 'react';
import { useSearchStore } from '@/stores/searchStore';

interface SearchInputProps {
  placeholder?: string;
  onSearch?: (query: string) => void;
}

export const SearchInput: React.FC<SearchInputProps> = ({
  placeholder = "Search products...",
  onSearch
}) => {
  const [query, setQuery] = useState('');
  const { isSearching, searchProducts } = useSearchStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      await searchProducts(query);
      onSearch?.(query);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="search-input">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={placeholder}
        disabled={isSearching}
        className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2"
      />
      <button
        type="submit"
        disabled={isSearching || !query.trim()}
        className="ml-2 px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50"
      >
        {isSearching ? 'Searching...' : 'Search'}
      </button>
    </form>
  );
};
```

## State Management Architecture

### State Structure

```typescript
// stores/searchStore.ts
import { create } from 'zustand';
import { Product } from '@/types/product';

interface SearchState {
  // 状态
  query: string;
  results: Product[];
  isSearching: boolean;
  error: string | null;
  suggestions: string[];

  // 操作
  setQuery: (query: string) => void;
  searchProducts: (query: string) => Promise<void>;
  clearResults: () => void;
  setError: (error: string | null) => void;
}

export const useSearchStore = create<SearchState>((set, get) => ({
  // 初始状态
  query: '',
  results: [],
  isSearching: false,
  error: null,
  suggestions: [],

  // 操作实现
  setQuery: (query) => set({ query }),

  searchProducts: async (query) => {
    set({ isSearching: true, error: null });
    try {
      const response = await fetch('/api/v1/service1/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });

      if (!response.ok) throw new Error('Search failed');

      const data = await response.json();
      set({ results: data.results, isSearching: false });
    } catch (error) {
      set({ error: error.message, isSearching: false });
    }
  },

  clearResults: () => set({ results: [], query: '', error: null }),
  setError: (error) => set({ error })
}));
```

### State Management Patterns

- **简单状态**: 使用useState管理组件本地状态
- **共享状态**: 使用Zustand管理跨组件状态
- **异步状态**: 在Zustand store中处理API调用和加载状态
- **错误处理**: 统一的错误状态管理
- **乐观更新**: 在用户操作时立即更新UI，然后同步到后端

## Routing Architecture

### Route Organization

```
pages/
├── index.tsx                    # 首页
├── search/
│   ├── index.tsx               # 搜索结果页
│   └── [query].tsx             # 动态搜索页面
├── products/
│   ├── [id].tsx                # 产品详情页
│   └── category/[category].tsx # 分类页面
├── account/
│   ├── profile.tsx             # 用户资料
│   ├── orders.tsx              # 订单历史
│   └── preferences.tsx         # 用户偏好
├── merchant/
│   ├── dashboard.tsx           # 商家仪表板
│   ├── products/
│   │   ├── list.tsx           # 产品列表
│   │   ├── new.tsx            # 新建产品
│   │   └── [id]/edit.tsx      # 编辑产品
│   └── complaints.tsx         # 投诉管理
├── admin/
│   ├── dashboard.tsx          # 管理员仪表板
│   ├── analytics.tsx          # 数据分析
│   ├── pricing.tsx            # 价格管理
│   └── forecasts.tsx          # 需求预测
├── api/                       # API路由
│   ├── auth/
│   └── products/
└── _app.tsx                   # 根组件
```

### Protected Route Pattern

```typescript
// components/auth/ProtectedRoute.tsx
import React from 'react';
import { useAuthStore } from '@/stores/authStore';
import { useRouter } from 'next/router';
import { useEffect } from 'react';

interface ProtectedRouteProps {
  children: React.ReactNode;
  requiredRole?: 'consumer' | 'merchant' | 'admin';
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({
  children,
  requiredRole
}) => {
  const { user, isAuthenticated } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
      return;
    }

    if (requiredRole && user?.role !== requiredRole) {
      router.push('/unauthorized');
    }
  }, [isAuthenticated, user, requiredRole, router]);

  if (!isAuthenticated || (requiredRole && user?.role !== requiredRole)) {
    return <div>Loading...</div>;
  }

  return <>{children}</>;
};
```

## Frontend Services Layer

### API Client Setup

```typescript
// services/apiClient.ts
import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:9000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器 - 添加认证token
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// 响应拦截器 - 统一错误处理
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

### Service Example

```typescript
// services/productService.ts
import { apiClient } from './apiClient';
import { Product } from '@/types/product';

export const productService = {
  async getProducts(params?: {
    category?: string;
    limit?: number;
    offset?: number;
  }): Promise<{ products: Product[]; total: number }> {
    const response = await apiClient.get('/api/v1/products', { params });
    return response.data;
  },

  async getProduct(id: number): Promise<Product> {
    const response = await apiClient.get(`/api/v1/products/${id}`);
    return response.data;
  },

  async createProduct(productData: Partial<Product>): Promise<Product> {
    const response = await apiClient.post('/api/v1/products', productData);
    return response.data;
  },

  async updateProduct(id: number, productData: Partial<Product>): Promise<Product> {
    const response = await apiClient.put(`/api/v1/products/${id}`, productData);
    return response.data;
  }
};
```

---

**详细前端架构说明**:
- **组件设计**: 采用原子设计理念，从基础UI组件到复杂功能组件的层次化组织
- **状态管理**: 使用Zustand提供简单而强大的状态管理，避免Redux的复杂性
- **路由保护**: 实现基于角色的路由保护，确保不同用户角色的访问权限
- **API集成**: 统一的API客户端设计，包含认证、错误处理和拦截器
- **TypeScript使用**: 保持类型定义简单，专注于API数据模型的类型安全
- **需要验证的假设**: 组件重用性、状态管理性能、路由保护的安全性、API错误恢复机制。

---
