import React from 'react';
import { View, Text, StyleSheet, ScrollView, FlatList } from 'react-native';

const colors = { cream: '#F8F3EA', wine: '#570228', lilac: '#B6A7CC' };

export default function ScansScreen() {
  const scans = [
    { id: '1', date: '2026-06-19', type: 'Advanced', credits: 10, status: 'SUCCESS' },
    { id: '2', date: '2026-06-18', type: 'Basic', credits: 5, status: 'SUCCESS' },
    { id: '3', date: '2026-06-17', type: 'Advanced', credits: 10, status: 'SUCCESS' },
    { id: '4', date: '2026-06-16', type: 'Basic', credits: 5, status: 'SUCCESS' },
  ];

  return (
    <ScrollView style={styles.container}>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Scan History</Text>
        {scans.map(scan => (
          <View key={scan.id} style={styles.scanCard}>
            <View style={styles.scanLeft}>
              <Text style={styles.scanDate}>{scan.date}</Text>
              <Text style={styles.scanType}>{scan.type} Scan</Text>
            </View>
            <View style={styles.scanRight}>
              <Text style={styles.scanCredits}>-{scan.credits}</Text>
              <View style={styles.statusBadge}><Text style={styles.statusText}>{scan.status}</Text></View>
            </View>
          </View>
        ))}
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Statistics</Text>
        <View style={styles.statCard}>
          <View><Text style={styles.statLabel}>Total Scans</Text><Text style={styles.statValue}>48</Text></View>
          <View style={styles.statDivider} />
          <View><Text style={styles.statLabel}>Basic</Text><Text style={styles.statValue}>12</Text></View>
          <View style={styles.statDivider} />
          <View><Text style={styles.statLabel}>Advanced</Text><Text style={styles.statValue}>36</Text></View>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream, padding: 16 },
  section: { marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: '700', color: colors.wine, marginBottom: 12 },
  scanCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 14, marginBottom: 10, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', borderWidth: 1, borderColor: colors.lilac },
  scanLeft: { flex: 1 },
  scanDate: { fontSize: 13, color: '#999', marginBottom: 4 },
  scanType: { fontSize: 14, fontWeight: '600', color: colors.wine },
  scanRight: { alignItems: 'flex-end' },
  scanCredits: { fontSize: 14, fontWeight: '700', color: '#666', marginBottom: 4 },
  statusBadge: { backgroundColor: `${colors.lilac}30`, paddingHorizontal: 8, paddingVertical: 4, borderRadius: 4 },
  statusText: { fontSize: 11, fontWeight: '600', color: colors.wine },
  statCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, flexDirection: 'row', justifyContent: 'space-around', alignItems: 'center', borderWidth: 1, borderColor: colors.lilac },
  statLabel: { fontSize: 12, color: '#999', fontWeight: '600', marginBottom: 4 },
  statValue: { fontSize: 18, fontWeight: '700', color: colors.wine },
  statDivider: { width: 1, height: 40, backgroundColor: '#f0f0f0' },
});
