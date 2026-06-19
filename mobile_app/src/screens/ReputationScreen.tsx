import React from 'react';
import { View, Text, StyleSheet, ScrollView } from 'react-native';

const colors = { cream: '#F8F3EA', wine: '#570228', lilac: '#B6A7CC', green: '#4EE69A' };

export default function ReputationScreen() {
  return (
    <ScrollView style={styles.container}>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Reputation Assessment</Text>
        <View style={styles.scoreCard}>
          <View style={styles.scoreContent}>
            <Text style={styles.scoreLabel}>Reputation Score</Text>
            <Text style={styles.scoreValue}>82</Text>
            <View style={styles.progressBar}><View style={[styles.progressFill, { width: '82%' }]} /></View>
            <Text style={styles.scoreStatus}>Low Risk</Text>
          </View>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Investor Recommendation</Text>
        <View style={styles.flagCard}>
          <View style={styles.greenFlag}><Text style={styles.flagText}>GREEN FLAG</Text></View>
          <Text style={styles.flagDescription}>Safe to engage</Text>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Risk Categories</Text>
        <View style={styles.riskGrid}>
          {['Legal', 'Financial', 'Governance', 'Fraud'].map((cat, i) => (
            <View key={i} style={styles.riskItem}><Text style={styles.riskLabel}>{cat}</Text><Text style={styles.riskValue}>0 issues</Text></View>
          ))}
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Verified Risks</Text>
        <View style={styles.noRisks}><Text style={styles.noRisksText}>No verified negative information found</Text></View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream, padding: 16 },
  section: { marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: '700', color: colors.wine, marginBottom: 12 },
  scoreCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 20, borderWidth: 1, borderColor: colors.lilac },
  scoreContent: { alignItems: 'center' },
  scoreLabel: { fontSize: 12, fontWeight: '600', color: '#999', marginBottom: 8 },
  scoreValue: { fontSize: 48, fontWeight: '700', color: colors.wine },
  progressBar: { width: '100%', height: 8, backgroundColor: '#f0f0f0', borderRadius: 4, marginVertical: 12, overflow: 'hidden' },
  progressFill: { height: '100%', backgroundColor: colors.lilac },
  scoreStatus: { fontSize: 14, fontWeight: '600', color: colors.wine },
  flagCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, borderWidth: 1, borderColor: colors.lilac, alignItems: 'center' },
  greenFlag: { backgroundColor: `${colors.green}20`, paddingHorizontal: 16, paddingVertical: 8, borderRadius: 6, marginBottom: 12 },
  flagText: { color: colors.green, fontWeight: '700', fontSize: 14 },
  flagDescription: { fontSize: 14, color: '#666' },
  riskGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 12 },
  riskItem: { flex: 1, backgroundColor: '#FFF', borderRadius: 12, padding: 16, borderWidth: 1, borderColor: colors.lilac, minWidth: '45%' },
  riskLabel: { fontSize: 13, fontWeight: '600', color: colors.wine, marginBottom: 8 },
  riskValue: { fontSize: 14, fontWeight: '600', color: '#666' },
  noRisks: { backgroundColor: '#FFF', borderRadius: 12, padding: 20, borderWidth: 1, borderColor: colors.lilac, alignItems: 'center' },
  noRisksText: { fontSize: 14, color: colors.lilac, fontWeight: '600' },
});
