import { ref } from 'vue'

const token = ref(localStorage.getItem('access_token') || '')
const username = ref(localStorage.getItem('username') || '')

export function useAuth() {
  const isLoggedIn = () => !!token.value

  function login(access: string, refresh: string, name: string) {
    token.value = access
    username.value = name
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
    localStorage.setItem('username', name)
  }

  function logout() {
    token.value = ''
    username.value = ''
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('username')
  }

  return { token, username, isLoggedIn, login, logout }
}
