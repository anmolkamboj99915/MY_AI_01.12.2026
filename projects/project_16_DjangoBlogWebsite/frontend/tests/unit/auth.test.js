import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import { mount } from '@vue/test-utils';
import AuthComponent from '@/components/AuthComponent.vue';
import { createPinia, setActivePinia } from 'pinia';
import { useAuthStore } from '@/stores/auth';

describe('AuthComponent', () => {
  let authStore;

  beforeEach(() => {
    setActivePinia(createPinia());
    authStore = useAuthStore();
  });

  afterEach(() => {
    authStore.$reset();
  });

  it('should render login form by default', () => {
    const wrapper = mount(AuthComponent);
    expect(wrapper.find('form').exists()).toBe(true);
    expect(wrapper.find('input[type="email"]').exists()).toBe(true);
    expect(wrapper.find('input[type="password"]').exists()).toBe(true);
  });

  it('should switch to register form when register button is clicked', async () => {
    const wrapper = mount(AuthComponent);
    await wrapper.find('button[type="button"]').trigger('click');
    expect(wrapper.find('h2').text()).toBe('Register');
    expect(wrapper.find('input[type="text"]').exists()).toBe(true);
  });

  it('should validate email format', async () => {
    const wrapper = mount(AuthComponent);
    const emailInput = wrapper.find('input[type="email"]');
    await emailInput.setValue('invalid-email');
    await wrapper.find('form').trigger('submit.prevent');
    expect(wrapper.find('.error-message').text()).toContain('Please enter a valid email');
  });

  it('should validate password length', async () => {
    const wrapper = mount(AuthComponent);
    const passwordInput = wrapper.find('input[type="password"]');
    await passwordInput.setValue('123');
    await wrapper.find('form').trigger('submit.prevent');
    expect(wrapper.find('.error-message').text()).toContain('Password must be at least 6 characters');
  });

  it('should login user with valid credentials', async () => {
    const wrapper = mount(AuthComponent);
    const emailInput = wrapper.find('input[type="email"]');
    const passwordInput = wrapper.find('input[type="password"]');

    await emailInput.setValue('test@example.com');
    await passwordInput.setValue('password123');
    await wrapper.find('form').trigger('submit.prevent');

    expect(authStore.isAuthenticated).toBe(true);
    expect(authStore.user.email).toBe('test@example.com');
  });

  it('should register user with valid data', async () => {
    const wrapper = mount(AuthComponent);
    await wrapper.find('button[type="button"]').trigger('click');

    const nameInput = wrapper.find('input[type="text"]');
    const emailInput = wrapper.find('input[type="email"]');
    const passwordInput = wrapper.find('input[type="password"]');

    await nameInput.setValue('Test User');
    await emailInput.setValue('new@example.com');
    await passwordInput.setValue('password123');
    await wrapper.find('form').trigger('submit.prevent');

    expect(authStore.isAuthenticated).toBe(true);
    expect(authStore.user.name).toBe('Test User');
  });

  it('should show error message for invalid login credentials', async () => {
    const wrapper = mount(AuthComponent);
    const emailInput = wrapper.find('input[type="email"]');
    const passwordInput = wrapper.find('input[type="password"]');

    await emailInput.setValue('wrong@example.com');
    await passwordInput.setValue('wrongpassword');
    await wrapper.find('form').trigger('submit.prevent');

    expect(wrapper.find('.error-message').text()).toContain('Invalid credentials');
  });

  it('should show error message for existing email during registration', async () => {
    const wrapper = mount(AuthComponent);
    await wrapper.find('button[type="button"]').trigger('click');

    const nameInput = wrapper.find('input[type="text"]');
    const emailInput = wrapper.find('input[type="email"]');
    const passwordInput = wrapper.find('input[type="password"]');

    await nameInput.setValue('Test User');
    await emailInput.setValue('existing@example.com');
    await passwordInput.setValue('password123');
    await wrapper.find('form').trigger('submit.prevent');

    expect(wrapper.find('.error-message').text()).toContain('Email already exists');
  });
});