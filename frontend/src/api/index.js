import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.message || error.message || '请求失败'
    return Promise.reject(new Error(message))
  }
)

// 聊天相关 API
export const chatApi = {
  // 流式对话（POST请求）
  stream(data, onMessage, onDone, onError) {
    const controller = new AbortController()

    fetch('/api/v1/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
      signal: controller.signal,
    })
      .then(response => {
        const reader = response.body.getReader()
        const decoder = new TextDecoder()

        const readChunk = () => {
          reader.read().then(({ done, value }) => {
            if (done) {
              onDone()
              return
            }

            const text = decoder.decode(value, { stream: true })
            const lines = text.split('\n')

            for (const line of lines) {
              if (line.startsWith('data: ')) {
                try {
                  const jsonStr = line.slice(6)
                  if (jsonStr.trim()) {
                    const data = JSON.parse(jsonStr)
                    if (data.type === 'content') {
                      onMessage(data.data)
                    } else if (data.type === 'done') {
                      onDone()
                      return
                    } else if (data.type === 'error') {
                      onError(data.data)
                      return
                    } else if (data.type === 'intent') {
                      // 意图识别结果，可以用于显示
                      console.log('Intent:', data.data)
                    }
                  }
                } catch (e) {
                  // 忽略解析错误
                }
              }
            }

            readChunk()
          })
        }

        readChunk()
      })
      .catch(error => {
        if (error.name !== 'AbortError') {
          onError(error.message)
        }
      })

    return {
      close: () => controller.abort()
    }
  },

  // 意图识别
  getIntent(query) {
    return api.get('/chat/intent', { params: { query } })
  },
}

// 词汇相关 API
export const vocabApi = {
  // 查询单词
  lookup(word) {
    return api.post('/chat/query', { query: `单词 ${word} 是什么意思` })
  },
}

// 用户相关 API
export const userApi = {
  // 登录
  login(data) {
    return api.post('/users/login', data)
  },

  // 注册
  register(data) {
    return api.post('/users/register', data)
  },

  // 获取用户信息
  getProfile() {
    return api.get('/users/me')
  },
}

// 学习相关 API
export const learningApi = {
  // 获取学习统计
  getStats() {
    return api.get('/learning/stats')
  },

  // 获取错题列表
  getMistakes(params) {
    return api.get('/learning/mistakes', { params })
  },

  // 获取学习进度
  getProgress(params) {
    return api.get('/learning/progress', { params })
  },
}

export default api
