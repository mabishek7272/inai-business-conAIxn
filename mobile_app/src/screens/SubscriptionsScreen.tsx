import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';

const colors = { cream: '#F8F3EA', wine: '#570228', lilac: '#B6A7CC', green: '#4EE69A' };

export default function SubscriptionsScreen() {
  const plans = [
    { name: 'Starter', credits: 100, price: 29, users: 5 },
    { name: 'Pro', credits: 300, price: 79, users: 12, current: true },
    { name: 'Max', credits: 1000, price: 199, users: 3 },
  ];

  return (
    <ScrollView style={styles.container}>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Available Plans</Text>
        {plans.map((plan, idx) => (
          <View key={idx} style={[styles.planCard, plan.current && styles.planCardCurrent]}>
            <View>
              <Text style={styles.planName}>{plan.name}</Text>
              <Text style={styles.planDetails}>{plan.credits} credits/month</Text>
              <Text style={styles.planUsers}>{plan.users} users</Text>
            </View>
            <View style={styles.planRight}>
              <Text style={styles.planPrice}>${plan.price}</Text>
              <TouchableOpacity style={[styles.btn, plan.current && styles.btnDisabled]}>
                <Text style={styles.btnText}>{plan.current ? 'Current' : 'Upgrade'}</Text>
              </TouchableOpacity>
            </View>
          </View>
        ))}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Current Subscription</Text>
        <View style={styles.infoCard}>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Plan</Text>
            <Text style={styles.infoValue}>Pro</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Credits/Month</Text>
            <Text style={styles.infoValue}>300</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Monthly Price</Text>
            <Text style={styles.infoValue}>$79</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Renewal Date</Text>
            <Text style={styles.infoValue}>2026-07-01</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Auto-Renew</Text>
            <Text style={[styles.infoValue, { color: colors.green }]}>Enabled</Text>
          </View>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream, padding: 16 },
  section: { marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: '700', color: colors.wine, marginBottom: 12 },
  planCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, marginBottom: 12, flexDirection: 'row', justifyContent: 'space-between', borderWidth: 1, borderColor: colors.lilac },
  planCardCurrent: { borderColor: colors.wine, borderWidth: 2 },
  planName: { fontSize: 16, fontWeight: '700', color: colors.wine, marginBottom: 4 },
  planDetails: { fontSize: 13, color: '#666' },
  planUsers: { fontSize: 12, color: '#999', marginTop: 4 },
  planRight: { alignItems: 'flex-end' },
  planPrice: { fontSize: 20, fontWeight: '700', color: colors.wine, marginBottom: 8 },
  btn: { backgroundColor: colors.wine, paddingHorizontal: 12, paddingVertical: 6, borderRadius: 6 },
  btnDisabled: { backgroundColor: '#CCC', opacity: 0.6 },
  btnText: { color: '#FFF', fontSize: 12, fontWeight: '600' },
  infoCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, borderWidth: 1, borderColor: colors.lilac },
  infoRow: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: '#f0f0f0' },
  infoLabel: { fontSize: 14, fontWeight: '600', color: colors.ink },
  infoValue: { fontSize: 14, fontWeight: '600', color: colors.wine },
});
