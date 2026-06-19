import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Alert } from 'react-native';
import { AuthContext } from '../../App';

const colors = { cream: '#F8F3EA', wine: '#570228', lilac: '#B6A7CC', ink: '#2A1620' };

export default function ProfileScreen() {
  const { signOut } = React.useContext(AuthContext);

  const handleLogout = () => {
    Alert.alert('Logout', 'Are you sure you want to logout?', [
      { text: 'Cancel', onPress: () => {} },
      { text: 'Logout', onPress: () => signOut(), style: 'destructive' },
    ]);
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>User Profile</Text>
        <View style={styles.profileCard}>
          <View style={styles.avatar}><Text style={styles.avatarText}>👤</Text></View>
          <View style={styles.profileInfo}>
            <Text style={styles.name}>User Name</Text>
            <Text style={styles.email}>ak@nuralx.com</Text>
            <Text style={styles.status}>Active Subscription</Text>
          </View>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Account Info</Text>
        <View style={styles.infoCard}>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Email</Text>
            <Text style={styles.infoValue}>ak@nuralx.com</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Plan</Text>
            <Text style={styles.infoValue}>Pro</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Member Since</Text>
            <Text style={styles.infoValue}>June 2026</Text>
          </View>
          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Total Scans</Text>
            <Text style={styles.infoValue}>48</Text>
          </View>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Settings</Text>
        <View style={styles.settingCard}><Text style={styles.settingText}>Notifications</Text><Text style={styles.toggle}>Enabled</Text></View>
        <View style={styles.settingCard}><Text style={styles.settingText}>Privacy</Text><Text style={styles.toggle}>Private</Text></View>
        <View style={styles.settingCard}><Text style={styles.settingText}>App Version</Text><Text style={styles.toggle}>1.0.0</Text></View>
      </View>

      <View style={styles.section}>
        <TouchableOpacity style={styles.logoutBtn} onPress={handleLogout}>
          <Text style={styles.logoutText}>Logout</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream, padding: 16 },
  section: { marginBottom: 24 },
  sectionTitle: { fontSize: 18, fontWeight: '700', color: colors.wine, marginBottom: 12 },
  profileCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, flexDirection: 'row', alignItems: 'center', borderWidth: 1, borderColor: colors.lilac },
  avatar: { width: 60, height: 60, borderRadius: 30, backgroundColor: colors.lilac, justifyContent: 'center', alignItems: 'center', marginRight: 16 },
  avatarText: { fontSize: 28 },
  profileInfo: { flex: 1 },
  name: { fontSize: 16, fontWeight: '700', color: colors.wine, marginBottom: 2 },
  email: { fontSize: 13, color: '#666', marginBottom: 4 },
  status: { fontSize: 12, fontWeight: '600', color: colors.lilac },
  infoCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 16, borderWidth: 1, borderColor: colors.lilac },
  infoRow: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: '#f0f0f0' },
  infoLabel: { fontSize: 14, fontWeight: '600', color: colors.ink },
  infoValue: { fontSize: 14, fontWeight: '600', color: colors.wine },
  settingCard: { backgroundColor: '#FFF', borderRadius: 12, padding: 14, marginBottom: 10, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', borderWidth: 1, borderColor: colors.lilac },
  settingText: { fontSize: 14, fontWeight: '600', color: colors.ink },
  toggle: { fontSize: 12, color: '#999' },
  logoutBtn: { backgroundColor: '#FF6B6B', borderRadius: 12, padding: 16, alignItems: 'center' },
  logoutText: { color: '#FFF', fontWeight: '700', fontSize: 16 },
});
