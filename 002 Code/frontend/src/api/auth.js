import apiClient from './client'

/**
 * 인증 관련 API
 */
export const authAPI = {
  /**
   * 로그인
   * @param {string} email - 사용자 이메일
   * @param {string} password - 비밀번호
   * @returns {Promise} 토큰 정보
   */
  async login(email, password) {
    try {
      const response = await apiClient.post('/auth/login', {
        email,
        password
      })
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || '로그인에 실패했습니다.'
      }
    }
  },

  /**
   * 회원가입
   * @param {Object} userData - 사용자 정보 (email, password, name)
   * @returns {Promise} 사용자 정보
   */
  async register(userData) {
    try {
      console.log('[AUTH] 회원가입 요청:', userData)
      const response = await apiClient.post('/auth/register', userData)
      console.log('[AUTH] 회원가입 성공:', response.data)
      return response.data
    } catch (error) {
      console.error('[AUTH] 회원가입 에러:', error)
      
      // 네트워크 에러 또는 타임아웃
      if (!error.response) {
        if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
          throw new Error('서버 응답이 지연되고 있습니다. 잠시 후 다시 시도해주세요.')
        }
        throw new Error('서버에 연결할 수 없습니다. 네트워크 연결을 확인해주세요.')
      }
      
      // 검증 에러 처리 (422)
      if (error.response?.status === 422) {
        const errorData = error.response.data
        // 여러 에러 메시지를 하나로 합치기
        if (errorData.errors && Array.isArray(errorData.errors)) {
          const errorMessages = errorData.errors.map(err => err.message || err.detail).filter(Boolean)
          if (errorMessages.length > 0) {
            throw new Error(errorMessages.join('\n'))
          }
        }
        throw new Error(errorData.message || errorData.detail || '입력한 정보를 확인해주세요')
      }
      
      // 기타 에러
      const errorMessage = error.response?.data?.detail || error.response?.data?.message || '회원가입에 실패했습니다.'
      throw new Error(errorMessage)
    }
  },

  /**
   * 로그아웃
   * @returns {Promise}
   */
  async logout() {
    try {
      await apiClient.post('/auth/logout')
      // 로컬 스토리지 정리
      localStorage.removeItem('access_token')
      localStorage.removeItem('userInfo')
      localStorage.removeItem('isLoggedIn')
      return {
        success: true
      }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || '로그아웃에 실패했습니다.'
      }
    }
  },

  /**
   * 현재 사용자 정보 조회
   * @returns {Promise} 사용자 정보
   */
  async getCurrentUser() {
    try {
      const response = await apiClient.get('/auth/me')
      return {
        success: true,
        data: response.data
      }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || '사용자 정보 조회에 실패했습니다.'
      }
    }
  }
}
