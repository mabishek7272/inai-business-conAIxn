import React, { useState, useEffect } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { StatusBar } from 'expo-status-bar';
import * as SecureStore from 'expo-secure-store';
import axios from 'axios';

// Screens
import LoginScreen from './src/screens/LoginScreen';
import DashboardScreen from './src/screens/DashboardScreen';
import CreditsScreen from './src/screens/CreditsScreen';
import SubscriptionsScreen from './src/screens/SubscriptionsScreen';
import ReputationScreen from './src/screens/ReputationScreen';
import ScansScreen from './src/screens/ScansScreen';
import ProfileScreen from './src/screens/ProfileScreen';

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

const API_BASE_URL = 'http://103.118.158.92:8080';

export const AuthContext = React.createContext({
  signIn: async (email: string, password: string) => {},
  signOut: async () => {},
  isSignedIn: false,
  user: null,
});

export default function App() {
  const [state, dispatch] = React.useReducer(
    (prevState: any, action: any) => {
      switch (action.type) {
        case 'RESTORE_TOKEN':
          return { ...prevState, isLoading: false, isSignedIn: !!action.payload };
        case 'SIGN_IN':
          return { ...prevState, isSignedIn: true, user: action.payload };
        case 'SIGN_OUT':
          return { ...prevState, isSignedIn: false, user: null };
      }
    },
    { isLoading: true, isSignedIn: false, user: null }
  );

  useEffect(() => {
    const bootstrapAsync = async () => {
      try {
        const token = await SecureStore.getItemAsync('userToken');
        dispatch({ type: 'RESTORE_TOKEN', payload: token });
      } catch (e) {
        console.error(e);
      }
    };
    bootstrapAsync();
  }, []);

  const authContext = React.useMemo(
    () => ({
      signIn: async (email: string, password: string) => {
        try {
          const response = await axios.post(`${API_BASE_URL}/v1/auth/login`, {
            email,
            password,
          });
          const token = response.data.access_token;
          await SecureStore.setItemAsync('userToken', token);
          axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
          dispatch({ type: 'SIGN_IN', payload: response.data.user });
          return response.data;
        } catch (error) {
          throw error;
        }
      },
      signOut: async () => {
        await SecureStore.deleteItemAsync('userToken');
        delete axios.defaults.headers.common['Authorization'];
        dispatch({ type: 'SIGN_OUT' });
      },
    }),
    []
  );

  const colors = {
    cream: '#F8F3EA',
    wine: '#570228',
    lilac: '#B6A7CC',
    ink: '#2A1620',
  };

  if (state.isLoading) {
    return <StatusBar barStyle="dark-content" />;
  }

  return (
    <AuthContext.Provider value={authContext}>
      <NavigationContainer>
        {state.isSignedIn ? (
          <Tab.Navigator
            screenOptions={{
              headerShown: true,
              tabBarActiveTintColor: colors.wine,
              tabBarInactiveTintColor: colors.ink,
              tabBarStyle: {
                backgroundColor: colors.cream,
                borderTopColor: colors.lilac,
                borderTopWidth: 1,
              },
              headerStyle: {
                backgroundColor: colors.cream,
              },
              headerTintColor: colors.wine,
              headerTitleStyle: {
                fontWeight: '600',
              },
            }}
          >
            <Tab.Screen
              name="Dashboard"
              component={DashboardScreen}
              options={{
                title: 'Dashboard',
                tabBarLabel: 'Dashboard',
              }}
            />
            <Tab.Screen
              name="Credits"
              component={CreditsScreen}
              options={{
                title: 'Credits',
                tabBarLabel: 'Credits',
              }}
            />
            <Tab.Screen
              name="Subscriptions"
              component={SubscriptionsScreen}
              options={{
                title: 'Plans',
                tabBarLabel: 'Plans',
              }}
            />
            <Tab.Screen
              name="Reputation"
              component={ReputationScreen}
              options={{
                title: 'Reputation',
                tabBarLabel: 'Reputation',
              }}
            />
            <Tab.Screen
              name="Profile"
              component={ProfileScreen}
              options={{
                title: 'Profile',
                tabBarLabel: 'Profile',
              }}
            />
          </Tab.Navigator>
        ) : (
          <Stack.Navigator
            screenOptions={{
              headerShown: false,
            }}
          >
            <Stack.Screen name="Login" component={LoginScreen} />
          </Stack.Navigator>
        )}
      </NavigationContainer>
      <StatusBar barStyle="dark-content" />
    </AuthContext.Provider>
  );
}
