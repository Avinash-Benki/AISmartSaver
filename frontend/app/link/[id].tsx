import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  ActivityIndicator,
  TouchableOpacity,
  Linking,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import api from '../../utils/api';

interface Link {
  id: string;
  url: string;
  title: string;
  content: string;
  description: string;
  category: string;
  created_at: string;
}

export default function LinkDetailScreen() {
  const { id } = useLocalSearchParams();
  const [link, setLink] = useState<Link | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    fetchLink();
  }, [id]);

  const fetchLink = async () => {
    try {
      const response = await api.get(`/links/${id}`);
      setLink(response.data);
    } catch (error) {
      console.error('Error fetching link:', error);
      Alert.alert('Error', 'Failed to load link details');
      router.back();
    } finally {
      setLoading(false);
    }
  };

  const handleOpenLink = (url: string) => {
    Linking.openURL(url);
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#6366f1" />
      </View>
    );
  }

  if (!link) {
    return (
      <View style={styles.centerContainer}>
        <Text>Link not found</Text>
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#1f2937" />
        </TouchableOpacity>
        <TouchableOpacity onPress={() => handleOpenLink(link.url)}>
          <Ionicons name="open-outline" size={24} color="#6366f1" />
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.content}>
        <View style={styles.categoryBadge}>
          <Text style={styles.categoryText}>{link.category}</Text>
        </View>

        <Text style={styles.title}>{link.title}</Text>

        <TouchableOpacity
          style={styles.urlContainer}
          onPress={() => handleOpenLink(link.url)}
        >
          <Ionicons name="link" size={16} color="#6366f1" />
          <Text style={styles.url} numberOfLines={1}>
            {link.url}
          </Text>
        </TouchableOpacity>

        {link.description && (
          <View style={styles.descriptionContainer}>
            <Text style={styles.descriptionTitle}>Summary</Text>
            <Text style={styles.description}>{link.description}</Text>
          </View>
        )}

        {link.content && (
          <View style={styles.contentContainer}>
            <View style={styles.contentHeader}>
              <Ionicons name="document-text" size={20} color="#6366f1" />
              <Text style={styles.contentTitle}>Full Content (Offline)</Text>
            </View>
            <Text style={styles.contentText}>{link.content}</Text>
          </View>
        )}

        <View style={styles.footer}>
          <Text style={styles.footerText}>
            Saved on {new Date(link.created_at).toLocaleDateString()}
          </Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#ffffff',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#ffffff',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  backButton: {
    padding: 8,
  },
  content: {
    flex: 1,
    paddingHorizontal: 20,
  },
  categoryBadge: {
    alignSelf: 'flex-start',
    backgroundColor: '#ede9fe',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    marginTop: 16,
  },
  categoryText: {
    color: '#7c3aed',
    fontSize: 12,
    fontWeight: '600',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
    marginTop: 16,
    lineHeight: 32,
  },
  urlContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 12,
    paddingVertical: 8,
  },
  url: {
    fontSize: 14,
    color: '#6366f1',
    marginLeft: 6,
    flex: 1,
  },
  descriptionContainer: {
    marginTop: 24,
    paddingTop: 24,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  descriptionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 8,
  },
  description: {
    fontSize: 15,
    color: '#4b5563',
    lineHeight: 24,
  },
  contentContainer: {
    marginTop: 24,
    paddingTop: 24,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  contentHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  contentTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
    marginLeft: 8,
  },
  contentText: {
    fontSize: 15,
    color: '#4b5563',
    lineHeight: 24,
  },
  footer: {
    marginTop: 32,
    marginBottom: 32,
    paddingTop: 24,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
    alignItems: 'center',
  },
  footerText: {
    fontSize: 13,
    color: '#9ca3af',
  },
});
