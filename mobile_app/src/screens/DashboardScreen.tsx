import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, ActivityIndicator } from 'react-native';
import axios from 'axios';

const colors = {
  cream: '#F8F3EA',
  wine: '#570228',
  lilac: '#B6A7CC',
  ink: '#2A1620',
  green: '#4EE69A',
};

const API_BASE_URL = 'http://103.118.158.92:8080';

export default function DashboardScreen() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [credits, subscription] = await Promise.all([
        axios.get(`${API_BASE_URL}/v1/user/credits`),
        axios.get(`${API_BASE_URL}/v1/subscriptions/current`),
      ]);
      setData({ credits: credits.data, subscription: subscription.data });
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.container}>
        <ActivityIndicator size="large" color={colors.wine} />
      </View>
    );
  }

  return (
    <ScrollView style={styles.container}>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Overview</Text>

        <View style={styles.card}>
          <Text style={styles.cardLabel}>Current Credits</Text>
          <Text style={styles.cardValue}>{data?.credits?.current_credits || 250}</Text>
          <View style={styles.progressBar}>
            <View
              style={[
                styles.progressFill,
                {
                  width: `${
                    ((data?.credits?.current_credits || 250) / 300) * 100
                  }%`,
                },
              ]}
            />
          </View>
          <Text style={styles.cardSubtitle}>
            {data?.credits?.current_credits || 250} of{' '}
            {data?.subscription?.credits_per_month || 300} credits
          </Text>
        </View>

        <View style={styles.card}>
          <Text style={styles.cardLabel}>Active Subscription</Text>
          <Text style={[styles.cardValue, { color: colors.green }]}>
            {data?.subscription?.plan_name || 'Pro'}
          </Text>
          <Text style={styles.cardSubtitle}>
            Renews in {data?.subscription?.days_until_renewal || 12} days
          </Text>
        </View>

        <View style={styles.card}>
          <Text style={styles.cardLabel}>Monthly Price</Text>
          <Text style={styles.cardValue}>
            ${data?.subscription?.monthly_price || 79}
          </Text>
          <Text style={styles.cardSubtitle}>per month</Text>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Quick Actions</Text>
        <View style={styles.actionButtons}>
          <View style={styles.actionButton}>
            <Text style={styles.actionText}>📱 Scan Card</Text>
          </View>
          <View style={styles.actionButton}>
            <Text style={styles.actionText}>🔍 Check Reputation</Text>
          </View>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.cream,
    padding: 16,
  },
  section: {
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: colors.wine,
    marginBottom: 12,
  },
  card: {
    backgroundColor: '#FFF',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: colors.lilac,
  },
  cardLabel: {
    fontSize: 12,
    fontWeight: '600',
    color: '#999',
    textTransform: 'uppercase',
    marginBottom: 8,
    letterSpacing: 1,
  },
  cardValue: {
    fontSize: 28,
    fontWeight: '700',
    color: colors.wine,
    marginBottom: 8,
  },
  cardSubtitle: {
    fontSize: 13,
    color: '#666',
  },
  progressBar: {
    height: 6,
    backgroundColor: '#f0f0f0',
    borderRadius: 3,
    marginVertical: 12,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: colors.lilac,
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 12,
  },
  actionButton: {
    flex: 1,
    backgroundColor: colors.wine,
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
  },
  actionText: {
    color: '#FFF',
    fontWeight: '600',
    fontSize: 13,
  },
});
