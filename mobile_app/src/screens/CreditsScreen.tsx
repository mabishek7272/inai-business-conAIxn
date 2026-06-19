import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, ActivityIndicator, FlatList } from 'react-native';
import axios from 'axios';

const colors = { cream: '#F8F3EA', wine: '#570228', lilac: '#B6A7CC', ink: '#2A1620' };
const API_BASE_URL = 'http://103.118.158.92:8080';

export default function CreditsScreen() {
  const [data, setData] = useState<any>(null);
  const [transactions, setTransactions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchCreditsData();
  }, []);

  const fetchCreditsData = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/v1/user/credits`);
      setData(response.data);
      setTransactions([
        { id: '1', date: '2026-06-19', type: 'Advanced Scan', amount: '-10', balance: '250' },
        { id: '2', date: '2026-06-18', type: 'Subscription Renewal', amount: '+300', balance: '260' },
        { id: '3', date: '2026-06-17', type: 'Basic Scan', amount: '-5', balance: '-40' },
      ]);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <View style={styles.container}><ActivityIndicator size="large" color={colors.wine} /></View>;

  return (
    <ScrollView style={styles.container}>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Credit Balance</Text>
        <View style={styles.card}>
          <Text style={styles.cardLabel}>Available Credits</Text>
          <Text style={styles.cardValue}>{data?.current_credits || 250}</Text>
          <View style={styles.progressBar}><View style={[styles.progressFill, { width: '75%' }]} /></View>
          <Text style={styles.cardSubtitle}>from {data?.total_allocated || 300} monthly</Text>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Pricing</Text>
        <View style={styles.priceCard}><Text style={styles.priceLabel}>Basic Scan</Text><Text style={styles.price}>5</Text><Text style={styles.priceUnit}>credits</Text></View>
        <View style={styles.priceCard}><Text style={styles.priceLabel}>Advanced Scan</Text><Text style={styles.price}>10</Text><Text style={styles.priceUnit}>credits</Text></View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Recent Transactions</Text>
        {transactions.map(item => (
          <View key={item.id} style={styles.transaction}>
            <View><Text style={styles.txType}>{item.type}</Text><Text style={styles.txDate}>{item.date}</Text></View>
            <View><Text style={[styles.txAmount, { color: item.amount.startsWith('+') ? colors.wine : '#666' }]}>{item.amount}</Text></View>
          </View>
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream, padding: 16 },
  section: { marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: '700', color: colors.wine, marginBottom: 12 },
  card: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, borderWidth: 1, borderColor: colors.lilac },
  cardLabel: { fontSize: 12, fontWeight: '600', color: '#999', textTransform: 'uppercase', marginBottom: 8, letterSpacing: 1 },
  cardValue: { fontSize: 28, fontWeight: '700', color: colors.wine, marginBottom: 8 },
  cardSubtitle: { fontSize: 13, color: '#666' },
  progressBar: { height: 6, backgroundColor: '#f0f0f0', borderRadius: 3, marginVertical: 12, overflow: 'hidden' },
  progressFill: { height: '100%', backgroundColor: colors.lilac },
  priceCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, marginBottom: 12, borderWidth: 1, borderColor: colors.lilac },
  priceLabel: { fontSize: 12, fontWeight: '600', color: '#999', marginBottom: 8 },
  price: { fontSize: 24, fontWeight: '700', color: colors.wine },
  priceUnit: { fontSize: 12, color: '#666' },
  transaction: { backgroundColor: '#FFF', borderRadius: 12, padding: 12, marginBottom: 8, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', borderWidth: 1, borderColor: colors.lilac },
  txType: { fontSize: 14, fontWeight: '600', color: colors.ink },
  txDate: { fontSize: 12, color: '#999', marginTop: 4 },
  txAmount: { fontSize: 14, fontWeight: '700' },
});
